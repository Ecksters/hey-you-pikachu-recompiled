"""English VRU transactions. No game, controller or native game code required."""

import csv
import importlib.util
import json
import struct
import time
from pathlib import Path

from adapter import TransportError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "runtime/vru-reference/derived"
# Import the project's decoder explicitly to avoid the stdlib trace module.
spec = importlib.util.spec_from_file_location(
    "vru_trace", ROOT / "docs/vru/tools/trace.py"
)
wire = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wire)


def catalog():
    with (DATA / "words.csv").open(encoding="utf-8-sig") as f:
        words = {int(r["id"]): r for r in csv.DictReader(f)}
    sets = {}
    with (DATA / "slots.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            ids = sets.setdefault(int(r["set"]), [])
            if int(r["slot"]) != len(ids):
                raise ValueError("Broken slot ordering")
            ids.append(int(r["id"]))
    return words, sets


def encode(word):
    v = [
        int(word["frames"]),
        int(word["count"]),
        *[int(x, 16) for x in word["units"].split()],
        int(word["checksum"], 16),
    ]
    wire.validate(v)
    if not all(v) or len(v) > 37:
        raise ValueError("Invalid US registration")
    return struct.pack(f"<{len(v) + 3}H", 3, 0, *v, 0).rjust(80, b"\0")


def mask_bytes(count, enabled):
    if not 1 <= count <= 255 or any(i < 0 or i >= count for i in enabled):
        raise ValueError("Mask slot out of range")
    n = (count + 7) // 8
    raw = sum(1 << i for i in set(range(count)) - set(enabled)).to_bytes(n, "little")
    raw += bytes(n % 2)
    return (b"\x04\0" + raw).rjust(40, b"\0")


class FullDictionary(Exception):
    def __init__(self, slot):
        self.slot = slot
        super().__init__(f"Device reports dictionary full at slot {slot}")


class Device:
    def __init__(self, adapter, log):
        self.adapter, self.log = adapter, log
        self.start = time.perf_counter()
        self.seq = 0
        self.trial = None
        self.active = False
        self.words = []

    def ms(self):
        return round((time.perf_counter() - self.start) * 1000, 3)

    def event(self, kind, **fields):
        self.seq += 1
        row = dict(seq=self.seq, ms=self.ms(), trial=self.trial, kind=kind, **fields)
        self.log.write(json.dumps(row) + "\n")
        return row["ms"]

    def tx(self, cmd, n):
        begin = self.ms()
        try:
            flag, rx = self.adapter.block(self.port, cmd, n)
        except Exception as err:
            self.event(
                "fault", sent=begin, port=self.port, tx=cmd.hex(), error=str(err)
            )
            raise
        self.event(
            "bus",
            sent=begin,
            port=self.port,
            tx=cmd.hex(),
            expected=n,
            flag=flag,
            rx=rx.hex(),
        )
        if flag != n or len(rx) != n:
            raise TransportError(f"{cmd.hex()} expected {n}, got flag {flag:02x}")
        wire.packet(f"{len(cmd):02x}.{n:02x}.{cmd.hex()}.{rx.hex()}")
        return rx

    def find(self):
        hits = []
        for self.port in (0, 1):
            try:
                if self.tx(b"\0", 3)[:2] == b"\0\x01":
                    hits.append(self.port)
            except TransportError:
                continue
        if len(hits) != 1:
            raise TransportError(f"Expected one VRU. Matching ports: {hits}")
        self.port = hits[0]
        self.event("adapter", firmware=self.adapter.version, port=self.port)

    def info(self):
        r = self.tx(b"\0", 3)
        if r[:2] != b"\0\x01" or r[2] & 2:
            raise TransportError("VRU disconnected or device error: " + r.hex())
        return r[2]

    def state(self):
        return int.from_bytes(self.tx(b"\x0b\0\0", 3)[:2], "little")

    def wait(self, timeout=0.5):
        end = time.monotonic() + timeout
        while self.info() & 1:
            if time.monotonic() >= end:
                raise TransportError("No pending VRU reply")
            time.sleep(0.002)
        return self.state()

    def control(self, op, arg):
        self.info()
        self.tx(struct.pack("<3BHH", 12, 0, 0, op, arg), 1)

    def converter(self, value):
        addr = value << 5 | wire.address_check(value)
        if self.tx(bytes([13]) + addr.to_bytes(2, "big"), 1)[0] & 1:
            raise TransportError("Converter setup rejected")

    def init(self):
        for v in (0xF0, 0x370, 0x40, 0x2B0, 0x18):
            self.converter(v)
        self.control(0, 1)
        state = self.wait()
        self.event("initialized", state=state)
        if state != 1:
            raise TransportError(f"Expected US init response 0001, got {state:04x}")

    def upload(self, payload):
        for i in range(0, len(payload), 20):
            self.tx(b"\x0a\0\0" + payload[i : i + 20], 1)

    def load(self, words):
        if self.active or not 1 <= len(words) <= 255:
            raise ValueError("Invalid dictionary or session")
        data = [encode(w) for w in words]
        self.event("load", ids=[int(w["id"]) for w in words])
        self.control(2, len(words))
        state = self.wait()
        if state:
            raise TransportError(f"Clear failed: {state:04x}")
        self.words = []
        for i, record in enumerate(data):
            self.info()
            self.upload(record)
            state = self.wait()
            if state == 0x100:
                self.event("full", slot=i)
                raise FullDictionary(i)
            if state:
                raise TransportError(f"Registration {i} failed: {state:04x}")
            self.words.append(words[i])
        self.event("loaded", count=len(words))

    def mask(self, enabled):
        if self.active:
            raise ValueError("Cannot mask during a listen")
        data = mask_bytes(len(self.words), enabled)
        self.event("mask", enabled=enabled, payload=data.hex())
        self.info()
        for block in (data[:20], data[20:]):
            self.upload(block)
            state = self.wait()
            if state & 0xFF00:
                raise TransportError(f"Mask rejected: {state:04x}")

    def arm(self):
        if self.active or not self.words:
            raise ValueError("Unexpected start")
        self.converter(0x40)
        self.active = True
        self.control(5, 0)
        return self.wait()

    def stop(self):
        if self.active:
            try:
                self.control(0, 7)
                state = self.wait()
                for _ in range(20):
                    if not state & 7:
                        break
                    time.sleep(0.01)
                    state = self.wait()
                self.event("stopped", state=state)
                if state & 7:
                    raise TransportError("Stop did not finish")
            finally:
                self.active = False
                self.converter(0)

    def read(self):
        self.control(0, 6)
        self.info()
        rx = self.tx(b"\x09\0\0", 37)
        self.active = False
        self.converter(0)
        prefix, flags, count, level, relative, duration, *tail = wire.result(rx)
        pairs = []
        for i in range(5):
            slot, distance = tail[2 * i : 2 * i + 2]
            w = self.words[slot] if slot < len(self.words) else {}
            pairs.append(
                {
                    "slot": slot,
                    "distance": distance,
                    "id": w.get("id"),
                    "label": w.get("label"),
                    "prompt": w.get("prompt"),
                }
            )
        return {
            "warning": flags,
            "count": count,
            "level": level,
            "relative": relative,
            "duration": duration,
            "ranks": pairs,
            "prefix": prefix,
            "trailer": tail[-1],
        }
