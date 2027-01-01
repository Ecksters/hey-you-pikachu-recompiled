"""Digital controls for the focus-mode speaker playback chain. Does not use hardware."""

import argparse
import json
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from bench import save_csv
from compare import DEFAULT_STORES, setup
from device import ROOT
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, resample_poly, sosfilt
from stimulus import prepare


def conditions(wav, item):
    if item["mode"] != "focus" or item["speed"] != 1 or item.get("gap") is not None:
        raise ValueError("Expected unmodified-speed focus sweep")
    samples, m = prepare(wav, "focus", item["gain"])
    if m["stimulus"] != item["stimulus"]:
        raise ValueError("Changed input")
    with wave.open(str(wav)) as f:
        if f.getparams()[:3] != (1, 2, 16000):
            raise ValueError("Need Voice Lab PCM")
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype("float64")
    x = resample_poly(x, 3, 1)
    x /= abs(x).max()
    start = item["trim_frames"]
    region = slice(start, start + len(samples))
    high = sosfilt(butter(2, 350, btype="highpass", fs=48000, output="sos"), x)

    def compress(y):
        rms = np.sqrt(np.maximum(0, uniform_filter1d(y * y, 3600)))
        return np.tanh(0.96 * y / np.maximum(rms, 0.027))

    inputs = {
        "normalize": x,
        "crop": x[region],
        "crop_highpass": high[region],
        "crop_compress": compress(x[region]),
        "focus": compress(high[region]),
    }
    channels = {
        k: np.asarray(v * item["gain"], dtype=np.float32) for k, v in inputs.items()
    }
    if not np.array_equal(channels["focus"], samples[:, 1]):
        raise ValueError("Control does not reproduce the paired signal")
    return channels


def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("--replay", type=Path, default=Path(__file__).resolve().parent)
    p.add_argument("--store", type=Path, action="append")
    a = p.parse_args()
    sys.path.insert(0, str(a.replay.resolve()))
    import replay

    lists, keys, final, _, _ = setup(replay, a.store or DEFAULT_STORES)
    schedule = json.loads((a.directory / "schedule.json").read_text())
    reference = json.loads((a.directory / "Zipformer.json").read_text())
    cases = []
    tests = []
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for n, case in enumerate(final):
            speaker, name, wav, sid, kind = case
            row = {
                "speaker": speaker,
                "prompt": name,
                "original": reference["source"][n]["choice"] == name,
            }
            rows.append(row)
            for tag, signal in conditions(wav, schedule[n]).items():
                vals = resample_poly(signal.astype("float64"), 1, 3)
                pcm = np.rint(vals * 32768).clip(-32768, 32767).astype("<i2")
                path = Path(tmp) / f"{n}-{tag}.wav"
                with wave.open(str(path), "wb") as dst:
                    dst.setparams((1, 2, 16000, 0, "NONE", ""))
                    dst.writeframes(pcm.tobytes())
                tests.append((n, tag))
                cases.append((speaker, name, path, sid, kind))
        slots = replay.zipformer(
            [ROOT / "runtime/vru_check.exe", ROOT / "runtime/zipformer"], lists, cases
        )
        for (n, tag), slot, (_, name, _, sid, _) in zip(
            tests, slots, cases, strict=True
        ):
            if tag == "focus" and slot != reference["playback"][n]["slot"]:
                raise ValueError("Changed baseline")
            rows[n][tag] = slot >= 0 and keys[sid][slot] == name
    print(
        len(rows),
        {k: sum(r[k] for r in rows) for k in rows[0] if k not in ("speaker", "prompt")},
    )
    save_csv(a.directory / "processing.csv", rows)


if __name__ == "__main__":
    main()
