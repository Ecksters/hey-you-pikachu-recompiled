"""Run from project root with python -m unittest discover -s hardware."""

import io
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import numpy as np
from adapter import TransportError, connected
from device import Device, encode, mask_bytes, wire
from stimulus import latest, prepare


class Fake:
    def __init__(self):
        self.writes = []
        self.closed = False

    def open_path(self, p):
        pass

    def send_feature_report(self, msg):
        self.writes.append(msg)
        return len(msg)

    def get_feature_report(self, i, n):
        return b"\x00\x043.4.0\x00" if self.writes[-1][1] == 4 else self.writes[-1]

    def close(self):
        self.closed = True


class Tests(unittest.TestCase):
    def test_pair_metrics(self):
        from score import summary

        rows = []
        pairs = [
            ("yes", "yes"),
            ("no", "no"),
            (None, None),
            ("yes", "no"),
            ("yes", None),
        ]
        for number, answers in enumerate(pairs):
            for index, answer in enumerate(answers, 1):
                rows.append(
                    {
                        "id": number,
                        "pass_id": index,
                        "target": "yes",
                        "speaker": 1,
                        "sid": 0,
                        "engine": answer,
                    }
                )
        totals = summary(rows, "engine")
        self.assertEqual([totals[k] for k in ("correct", "wrong", "none")], [4, 3, 3])
        self.assertEqual(
            [
                totals[k]
                for k in ("correct_twice", "same_wrong", "none_twice", "changed")
            ],
            [1, 1, 1, 2],
        )
        with self.assertRaises(ValueError):
            summary(rows[:-1], "engine")
        with self.assertRaises(ValueError):
            summary(rows + rows[:1], "engine")

    def test_release_on_error(self):
        f = Fake()
        devices = [{"path": b"x", "interface_number": 1, "usage_page": 0xFF00}]
        with (
            patch("hid.enumerate", return_value=devices),
            patch("hid.device", return_value=f),
            self.assertRaises(KeyboardInterrupt),
            connected() as a,
        ):
            self.assertEqual(a.version, "3.4.0")
            raise KeyboardInterrupt
        self.assertEqual([w[:3] for w in f.writes[1:]], [b"\0\3\1", b"\0\3\0"])
        self.assertTrue(f.closed)

    def test_masks(self):
        for n, enabled, suffix in [
            (5, [3], "04001700"),
            (10, [0, 7, 9], "04007e01"),
            (10, [1, 8], "0400fd02"),
        ]:
            self.assertEqual(
                mask_bytes(n, enabled), bytes.fromhex(suffix).rjust(40, b"\0")
            )
        large = mask_bytes(161, [0, 15, 16, 160])
        self.assertEqual(large[16:21].hex(), "0400fe7ffe")
        self.assertEqual(large[-2:], b"\0\0")
        with self.assertRaises(ValueError):
            mask_bytes(10, [10])

    def test_word(self):
        r = {"frames": "3", "count": "1", "units": "0423", "checksum": "fbd9"}
        self.assertEqual(wire.registration(encode(r), "US"), "0003 0001 0423 FBD9")
        r["checksum"] = "0000"
        with self.assertRaises(ValueError):
            encode(r)

    def test_transport(self):
        d = Device(None, io.StringIO())
        d.port = 1
        for flag, data, err in [
            (0x83, "ffffff", TransportError),
            (3, "010000", ValueError),
        ]:
            with patch.object(d, "adapter") as fake:
                fake.block.return_value = flag, bytes.fromhex(data)
                with self.assertRaises(err):
                    d.state()

    def test_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "005-word"
            folder.mkdir()
            for n in (1, 2):
                path = folder / f"{n}.wav"
                with wave.open(str(path), "wb") as w:
                    w.setparams((1, 2, 16000, 0, "NONE", ""))
                    w.writeframes(
                        (np.sin(np.arange(16000) * 0.25) * 3000).astype("<i2").tobytes()
                    )
            self.assertEqual(latest(tmp, "word"), path)
            for mode in ("plain", "focus"):
                raw, _ = prepare(path, mode, 0.4)
                gap, _ = prepare(path, mode, 0.4, gap=400, split=500)
                self.assertEqual(len(gap) - len(raw), 19200)
                self.assertFalse(gap[:, 0].any())
                self.assertTrue(gap[:, 1].any())
                self.assertLessEqual(abs(gap).max(), 0.401)
                self.assertFalse(gap[24000:43200].any())


if __name__ == "__main__":
    unittest.main()
