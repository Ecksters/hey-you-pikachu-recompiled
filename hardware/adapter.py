"""Raphnet dual N64 v3.4, vendor interface. Only volatile polling control and Joybus I/O."""

import time
from contextlib import contextmanager

import hid


class TransportError(RuntimeError):
    pass


class Adapter:
    def __init__(self, dev):
        self.dev = dev

    def request(self, cmd):
        pad = b"\xff" if cmd[0] == 0x81 else b"\0"
        if len(cmd) > 63 or cmd[0] not in (3, 4, 0x81):
            raise ValueError("Unsupported adapter command")
        if self.dev.send_feature_report(b"\0" + cmd.ljust(63, pad)) != 64:
            raise TransportError("Short USB write")
        deadline = time.monotonic() + 0.5
        while time.monotonic() < deadline:
            data = bytes(self.dev.get_feature_report(0, 64))
            if len(data) > 1:
                if data[1] != cmd[0]:
                    raise TransportError(
                        "Unexpected report. Close any other adapter tools."
                    )
                return data[1:]
            time.sleep(0.001)
        raise TransportError("No response from adapter")

    def block(self, channel, tx, size):
        if channel not in (0, 1) or not 1 <= size <= 61 or not 1 <= len(tx) <= 59:
            raise ValueError("Invalid block")
        reply = self.request(bytes([0x81, channel, len(tx), size]) + tx)
        if len(reply) != 63:
            raise TransportError("Short block report")
        return reply[1], reply[2 : 2 + size]


@contextmanager
def connected():
    paths = [
        d["path"]
        for d in hid.enumerate(0x289B, 0x0036)
        if d["interface_number"] == 1 and d["usage_page"] == 0xFF00
    ]
    if len(paths) != 1:
        raise TransportError(f"Expected one dual N64 v3.4 adapter, found {len(paths)}")
    dev = hid.device()
    dev.open_path(paths[0])
    try:
        a = Adapter(dev)
        a.version = a.request(b"\x04")[1:].rstrip(b"\0").decode("ascii")
        try:
            a.request(b"\x03\x01")
            yield a
        finally:
            a.request(b"\x03\x00")
    finally:
        dev.close()
