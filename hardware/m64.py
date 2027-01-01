"""Windows x64 NPGE timing lab. Uses a private Mupen config and a copy of the EEPROM."""

import argparse
import csv
import ctypes as c
import json
import os
import shutil
import struct
import time
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = c.c_void_p
I = c.c_int
B = c.POINTER(c.c_ubyte)
clock = time.perf_counter


def check(error):
    if error:
        raise RuntimeError(f"Mupen error {error}")


def manual_buttons(sdl):
    # SDL2 physical scancodes, local to the focused emulator window.
    if not sdl.SDL_GetKeyboardFocus():
        return 0
    key = sdl.SDL_GetKeyboardState(None)
    buttons = (key[29] << 5) | (key[40] << 4) | (key[4] << 7) | (key[5] << 6)
    x = 80 * (key[79] - key[80])
    y = 80 * (key[82] - key[81])
    return buttons | ((x & 255) << 16) | ((y & 255) << 24)


def run(args, stack):
    base = args.bundle.resolve()
    app = args.data.resolve()
    rom = (app / "hyp.n64.us.1.0.z64").read_bytes()
    if rom[0x3B:0x3F] != b"NPGE" or rom[16:24].hex() != "d3f10e5d052ea579":
        raise ValueError("Requires the US 1.0 ROM")
    out = (
        ROOT
        / "runtime/hardware"
        / datetime.now().strftime("game-" + args.mode + "-%Y%m%d-%H%M%S-%f")
    )
    out.mkdir(parents=True)
    print(out, flush=True)
    shutil.copyfile(
        app / "saves/hyp.n64.us.1.0.bin", out / "Hey You, Pikachu! (U) [!].eep"
    )
    log = stack.enter_context((out / "trace.jsonl").open("w", buffering=1))
    rows = csv.writer(
        stack.enter_context((out / "frames.csv").open("w", newline="", buffering=1))
    )
    rows.writerow(
        ["time", "frame", "buttons", "status", "mode", "scale", "anim", "sdk", "result"]
    )
    player = None
    device = None
    state = {
        "frame": -1,
        "buttons": 0,
        "start": None,
        "playback": False,
        "error": None,
        "words": 0,
    }
    t0 = clock()

    def event(kind, **data):
        row = dict(t=round(clock() - t0, 5), f=state["frame"], kind=kind, **data)
        print(json.dumps(row), file=log)
        if kind not in ("bus", "word", "debug"):
            print(row, flush=True)

    replay = None
    if args.replay:
        if args.mode != "core" or args.play:
            raise ValueError("Use --replay in silent core mode")
        import device as bench

        source = [json.loads(line) for line in args.replay.read_text().splitlines()]
        w, sets = bench.catalog()
        uploaded = b"".join(
            bytes.fromhex(e["tx"])[3:]
            for e in source
            if e.get("tx", "").startswith("0a")
        )
        if uploaded != b"".join(bench.encode(w[k]) for k in sets[0]):
            raise ValueError("Trace must use exactly the unmasked NPGE title set")
        if args.replay.name == "trace.jsonl":
            replay = {}
            seq = 0
            for e in source:
                if e["kind"] == "listen":
                    seq += 1
                    begin = e["t"]
                    states = []
                elif e.get("tx") == "0b0000" and seq:
                    states.append(
                        (
                            e["t"] - begin,
                            int.from_bytes(bytes.fromhex(e["rx"])[:2], "little"),
                        )
                    )
                elif e.get("tx") == "090000":
                    if [v for t, v in states] != [1, 5, 0]:
                        raise ValueError(
                            "Replay requires a simple BUSY to READY sequence"
                        )
                    response = bytes.fromhex(e["rx"])
                    bench.wire.result(response)
                    replay[seq] = (states[1][0], states[2][0], response[4:34])
        else:
            trial = [e for e in source if e.get("trial") == args.trial]
            (report,) = [e["report"] for e in trial if e["kind"] == "summary"]
            (response,) = [
                bytes.fromhex(e["rx"]) for e in trial if e.get("tx") == "090000"
            ]
            bench.wire.result(response)
            if [s for t, s in report["states"]] != [1, 5, 0]:
                raise ValueError("Need one completed utterance")
            replay = {
                1: (
                    report["states"][1][0] / 1000,
                    report["states"][2][0] / 1000,
                    response[4:34],
                )
            }
        if not replay:
            raise ValueError("Trace has no results to replay")
        event(
            "replay",
            source=args.replay.parent.name,
            trial=args.trial,
            listens=list(replay),
        )
    event(
        "setup",
        mode=args.mode,
        manual=args.manual,
        z=args.z,
        hold=args.hold,
        lead=args.lead,
        busy=args.busy,
    )
    if args.mode == "raw":
        import adapter

        if args.play:
            import stimulus

            audio, meta = stimulus.prepare(
                args.play.resolve(),
                "focus",
                0.88,
                gap=args.gap,
                split=510 if args.gap else None,
            )
            event("stimulus", **meta)
            player = stimulus.Player(stimulus.output(stimulus.DEFAULT_DEVICE), audio)
            stack.callback(player.close)
        device = stack.enter_context(adapter.connected())
        ports = [
            i
            for i in (0, 1)
            if device.block(i, b"\0", 3) in [(3, b"\0\1\0"), (3, b"\0\1\1")]
        ]
        if len(ports) != 1:
            raise RuntimeError(f"Expected one VRU, got {ports}")
        port = ports[0]
        event("connected", port=port, fw=device.version)
    elif args.play:
        raise ValueError("Only raw mode can play audio")
    os.chdir(out)
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    stack.enter_context(os.add_dll_directory(str(base)))
    if args.manual:
        sdl = c.CDLL(str(base / "SDL2.dll"))
        sdl.SDL_GetKeyboardFocus.restype = P
        sdl.SDL_GetKeyboardState.restype = B
        sdl.SDL_SetWindowTitle.argtypes = [P, c.c_char_p]
    core = c.CDLL(str(base / "mupen64plus.dll"))
    core.DebugMemGetPointer.restype = P
    cmd = core.CoreDoCommand

    @c.CFUNCTYPE(None, P, I, c.c_char_p)
    def debug(ctx, level, msg):
        text = msg.decode(errors="replace")
        event("debug", level=level, message=text)
        if level <= 2:
            print(text, flush=True)

    check(core.CoreStartup(0x020106, bytes(out), bytes(base), None, debug, None, None))
    section = P()
    check(core.ConfigOpenSection(b"Core", c.byref(section)))
    for key in [b"SaveSRAMPath", b"SaveStatePath", b"ScreenshotPath"]:
        check(core.ConfigSetParameter(section, key, 4, bytes(out)))
    check(cmd(1, len(rom), rom))
    libs = []
    for kind, name in [
        (2, "video-" + args.video),
        (3, "audio-sdl"),
        (4, "probe"),
        (1, "rsp-hle"),
    ]:
        path = "probe.dll" if kind == 4 else f"mupen64plus-{name}.dll"
        lib = c.CDLL(str(base / path))
        if kind == 4:
            bridge = lib
            bridge.Connect(None, int(args.mode == "raw"))
        else:
            check(lib.PluginStartup(P(core._handle), None, debug))
        check(core.CoreAttachPlugin(kind, P(lib._handle)))
        libs.append((kind, lib))

    def fail(err):
        if not state["error"]:
            state["error"] = repr(err)
            event("error", message=repr(err))
            cmd(6, 0, None)
        return 0

    def start():
        state["start"] = clock()
        state["seq"] = state.get("seq", 0) + 1
        event("listen")

    @c.CFUNCTYPE(I, I, B)
    def handle(kind, p):
        try:
            if device is not None and kind not in (0, 4):
                raise RuntimeError("Unexpected emulated VRU callback in hardware run")
            if kind == 0:
                return state["buttons"]
            if kind == 3:
                if state["start"] is None:
                    return 0
                if replay:
                    interval = replay.get(state["seq"])
                    return (
                        32
                        if interval
                        and interval[0] <= clock() - state["start"] < interval[1]
                        else 0
                    )
                age = clock() - state["start"] - args.lead
                return 32 if not state.get("answered") and 0 <= age < args.busy else 0
            if kind == 4:
                n, m = p[0] & 63, p[1] & 63
                if not n or (n, m) != {
                    0: (1, 3),
                    1: (1, 4),
                    255: (1, 3),
                    9: (3, 37),
                    10: (23, 1),
                    11: (3, 3),
                    12: (7, 1),
                    13: (3, 1),
                }.get(p[2]):
                    raise ValueError(f"Unexpected port 4 packet {n} {m} {p[2]}")
                tx = bytes(p[2 : 2 + n])
                if tx[0] == 13 and tx[1:].hex() not in (
                    "1e0c",
                    "6e07",
                    "080e",
                    "5618",
                    "030f",
                    "0000",
                ):
                    raise ValueError(f"Unknown converter command {tx.hex()}")
                sent = clock() - t0
                flag, rx = device.block(port, tx, m)
                if not args.manual or tx[0] not in (0, 1) or state["buttons"] & 32:
                    event("bus", tx=tx.hex(), rx=rx.hex(), flag=flag, sent=sent)
                if flag != m:
                    return 0
                for k, v in enumerate(rx):
                    p[n + 2 + k] = v
                if tx.hex() == "0c000005000000":
                    start()
                return 1
            if kind == 6:
                start()
            elif kind == 7:
                state["words"] = 0
                event("clear", count=p[0])
            elif kind == 8:
                state["words"] += 1
                event("word", n=state["words"])
            else:
                if kind == 10:
                    state["answered"] = True
                    if replay:
                        if not p or state["words"] != 59:
                            raise ValueError(
                                "Check bridge version and title dictionary"
                            )
                        answer = replay[state["seq"]][2]
                        c.memmove(p, answer, len(answer))
                        event("delivered", seq=state["seq"], payload=answer.hex())
                event({5: "stop", 9: "mask", 10: "result"}[kind])
            return 0
        except Exception as e:  # noqa: BLE001 - never unwind across a ctypes callback
            return fail(e)

    bridge.Connect(handle, int(args.mode == "raw"))
    shots = []

    @c.CFUNCTYPE(None, c.c_uint)
    def frame(i):
        try:
            state["frame"] = i
            now = clock() - t0
            z = now - args.z
            if args.manual:
                buttons = manual_buttons(sdl)
                if i % 120 == 0:
                    window = sdl.SDL_GetKeyboardFocus()
                    if window:
                        sdl.SDL_SetWindowTitle(
                            window,
                            b"Mupen64Plus | Physical VRU | Enter: Start   Z: Talk   A / B   Arrows: Stick   Esc: Quit",
                        )
                        if not state.get("focused"):
                            event("keyboard_ready")
                            state["focused"] = True
            else:
                buttons = 16 if 13 <= now < 13.25 else 32 if 0 <= z < args.hold else 0
            if state["buttons"] != buttons:
                state["buttons"] = buttons
                event("pad", buttons=buttons)
            if (
                player
                and not state["playback"]
                and state["start"]
                and clock() - state["start"] >= args.lead
                and buttons == 32
            ):
                state["playback"] = True
                player.stream.start()
                event("play")
            if not args.manual and now > args.z + args.hold + 2:
                cmd(6, 0, None)
                return
            if args.manual:
                if buttons & 32:
                    state["trace_until"] = now + 3
                if now > state.get("trace_until", 0):
                    return
            elif z < -0.6:
                return
            ram = core.DebugMemGetPointer(1)
            if ram:

                def read(a, fmt="i"):
                    return struct.unpack(
                        "<" + fmt, c.string_at(ram + a, struct.calcsize(fmt))
                    )[0]

                rows.writerow(
                    [
                        round(now, 5),
                        i,
                        buttons,
                        read(0xF8AC4),
                        read(0xF01EC),
                        round(read(0xF01F0, "f"), 6),
                        round(read(0xF01E0, "f"), 5),
                        read(0xF8B04 ^ 3, "B"),
                        read(0xF8AD4),
                    ]
                )
            if not args.manual and i % 4 == 0:
                w, h = I(), I()
                gfx = libs[0][1]
                gfx.ReadScreen2(None, c.byref(w), c.byref(h), 1)
                if 0 < w.value <= 1920 and 0 < h.value <= 1080:
                    buf = c.create_string_buffer(w.value * h.value * 3)
                    gfx.ReadScreen2(buf, c.byref(w), c.byref(h), 1)
                    shots.append((i, w.value, h.value, buf))
        except Exception as e:  # noqa: BLE001 - stop the emulator on any capture failure
            fail(e)

    check(cmd(15, 0, frame))
    t0 = clock()
    check(cmd(5, 0, None))
    if player and state["playback"]:
        event(
            "audio",
            dac=player.first - t0 if player.first else None,
            errors=player.status,
            frames=player.cursor,
        )
    for kind, lib in reversed(libs):
        core.CoreDetachPlugin(kind)
        if kind != 4:
            lib.PluginShutdown()
    cmd(2, 0, None)
    core.CoreShutdown()
    event("end", words=state["words"], shots=len(shots))
    from PIL import Image

    for i, w, h, b in shots:
        Image.frombytes("RGB", (w, h), b.raw, "raw", "RGB", 0, -1).save(
            out / f"{i}.png"
        )
    if state["error"]:
        raise RuntimeError(state["error"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["raw", "core"])
    parser.add_argument(
        "--manual",
        action="store_true",
        help="Keyboard on port 1, physical VRU on port 4, no playback or timer",
    )
    parser.add_argument(
        "--bundle", type=Path, default=ROOT.parents[1] / "work/m64-win/Release"
    )
    parser.add_argument(
        "--data", type=Path, default=ROOT.parent / "HeyYouPikachuRecompiled/data"
    )
    parser.add_argument("--video", choices=["rice", "glide64mk2"], default="rice")
    parser.add_argument("--play", type=Path)
    parser.add_argument(
        "--replay", type=Path, help="Standalone bench events.jsonl from set 0"
    )
    parser.add_argument("--trial", type=int, default=1)
    parser.add_argument("--z", type=float, default=23)
    parser.add_argument("--hold", type=float, default=3.7)
    parser.add_argument("--lead", type=float, default=0.4)
    parser.add_argument("--busy", type=float, default=1.1)
    parser.add_argument("--gap", type=int, choices=[200, 400, 420, 450, 600])
    args = parser.parse_args()
    if args.manual and (args.mode != "raw" or args.play or args.replay):
        parser.error("--manual requires raw mode with no playback or replay")
    with ExitStack() as resources:
        run(args, resources)
