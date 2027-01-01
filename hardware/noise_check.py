"""Input-only noise measurement. No playback, monitoring, mixer changes or saved audio."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks, welch

RATE = 48000
NAME = "Microphone (2- USB Advanced Audio Device)"


def db(amplitude):
    return round(float(20 * np.log10(max(float(amplitude), 1e-9))), 2)


def analyze(x):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 1 or len(x) < RATE or not np.isfinite(x).all():
        raise ValueError("Expected one channel of finite samples, at least one second")
    y = x - x.mean()
    f, power = welch(y, RATE, nperseg=RATE, scaling="density")
    peaks = find_peaks(power, distance=5)[0]
    peaks = peaks[(f[peaks] >= 10) & (f[peaks] < 20000)]
    strongest = sorted(peaks, key=lambda i: power[i], reverse=True)[:8]
    blocks = y[: len(y) // 4800 * 4800].reshape(-1, 4800)
    rms = np.sqrt(np.mean(blocks**2, axis=1))
    bands = [
        (10, 45),
        (48, 52),
        (58, 62),
        (98, 102),
        (118, 122),
        (150, 300),
        (300, 4000),
        (4000, 20000),
    ]
    return {
        "peak_dbfs": db(np.max(abs(x))),
        "near_full_scale_samples": int((abs(x) >= 0.999).sum()),
        "mean_sample": float(x.mean()),
        "rms_dbfs": db(np.sqrt(np.mean(y * y))),
        "100ms_rms_percentiles_dbfs": [db(v) for v in np.percentile(rms, [10, 50, 90])],
        "bands_rms_dbfs": {
            f"{a}-{b} Hz": db(np.sqrt(power[(f >= a) & (f <= b)].sum()))
            for a, b in bands
        },
        "spectral_peaks_hz_dbfs_per_hz": [
            [int(f[i]), db(np.sqrt(power[i]))] for i in strongest
        ],
    }


def measure(shared=False):
    import sounddevice as sd

    candidates = [
        i
        for i, d in enumerate(sd.query_devices())
        if d["name"] == NAME
        and d["max_input_channels"] == 2
        and sd.query_hostapis(d["hostapi"])["name"] == "Windows WASAPI"
    ]
    if len(candidates) != 1:
        raise RuntimeError(
            "Expected one matching WASAPI device. No other inputs permitted."
        )
    chunks = []
    with sd.InputStream(
        device=candidates[0],
        samplerate=RATE,
        channels=2 if shared else 1,
        dtype="float32",
        extra_settings=sd.WasapiSettings(exclusive=not shared),
    ) as stream:
        for n in range(42):
            block, overflow = stream.read(4800)
            if overflow:
                raise RuntimeError("Audio buffer overflow")
            if n >= 2:
                chunks.append(block.copy())
    return np.concatenate(chunks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--capture", action="store_true", help="Read 4.2 seconds from the specified mic"
    )
    parser.add_argument("--summary", type=Path, help="Write statistics only")
    parser.add_argument(
        "--shared",
        action="store_true",
        help="Use the Windows shared stereo path instead of exclusive mono",
    )
    args = parser.parse_args()
    if not args.capture:
        parser.print_help()
        return
    x = measure(args.shared)
    result = {
        "device": NAME,
        "rate": RATE,
        "shared": args.shared,
        "channels": [analyze(ch) for ch in x.T],
    }
    message = json.dumps(result, indent=2)
    if args.summary:
        with args.summary.open("x", encoding="utf-8") as f:
            f.write(message + "\n")
    print(message)


if __name__ == "__main__":
    main()
