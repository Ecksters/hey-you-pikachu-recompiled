"""Local WAV sources only. Never opens an audio input or alters the system mixer."""

import hashlib
import time
import wave
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, resample_poly, sosfilt

RATE = 48000
DEFAULT_DEVICE = "SPDIF Interface (2- USB Advanced Audio Device)"


def output(name):
    import sounddevice as sd

    choices = [
        i
        for i, d in enumerate(sd.query_devices())
        if d["name"] == name
        and d["max_output_channels"] >= 2
        and sd.query_hostapis(d["hostapi"])["name"] == "Windows WASAPI"
    ]
    if len(choices) != 1:
        raise ValueError(
            "Need exactly one matching stereo WASAPI output. Run --outputs."
        )
    sd.check_output_settings(
        device=choices[0], samplerate=RATE, channels=2, dtype="float32"
    )
    return choices[0]


def latest(store, prompt):
    folders = [
        p
        for p in Path(store).iterdir()
        if p.is_dir() and p.name.partition("-")[2] == prompt
    ]
    if len(folders) != 1:
        raise ValueError(f"Missing or ambiguous prompt {prompt!r}")
    takes = sorted(folders[0].glob("*.wav"))
    if not takes:
        raise ValueError(f"No take for {prompt}")
    return takes[-1]


def prepare(path, mode, gain, speed=1.0, gap=None, split=None):
    with wave.open(str(path)) as f:
        rate, channels = f.getframerate(), f.getnchannels()
        if (
            f.getsampwidth() != 2
            or channels not in (1, 2)
            or f.getnframes() > rate * 10
        ):
            raise ValueError(
                "Provide a mono or stereo 16-bit PCM WAV of at most 10 seconds"
            )
        x = (
            np.frombuffer(f.readframes(f.getnframes()), "<i2")
            .reshape(-1, channels)
            .mean(axis=1)
        )
    if (
        not 0 < gain <= 0.95
        or not 0.7 <= speed <= 1.4
        or not x.size
        or abs(x).max() < 3
    ):
        raise ValueError("Invalid playback settings or empty audio")
    # Split position refers to the untrimmed source. Insert after speed conversion below.
    if gap is not None and (
        split is None or not 0 < split < len(x) * 1000 / rate or not 0 <= gap <= 3000
    ):
        raise ValueError("Need a valid source split (ms) and gap of 0..3000 ms")
    x = resample_poly(x, RATE, round(rate * speed))
    x /= abs(x).max()
    if mode == "focus":
        x = sosfilt(butter(2, 350, btype="highpass", fs=RATE, output="sos"), x)
    elif mode != "plain":
        raise ValueError("Unknown processing")
    l, r = np.flatnonzero(abs(x) > 0.045)[[0, -1]]
    offset = max(0, int(l) - 4000)
    x = x[offset : r + 3000].copy()
    if mode == "focus":
        rms = np.sqrt(np.maximum(0, uniform_filter1d(x * x, 3600)))
        x = np.tanh(0.96 * x / np.maximum(rms, 0.027))
    if gap is not None:
        point = round(split * RATE / (1000 * speed)) - offset
        if not 240 < point < len(x) - 240:
            raise ValueError("Split outside trimmed speech")
        if gap:
            fade = np.linspace(1, 0, 240)
            x[point - 240 : point] *= fade
            x[point : point + 240] *= fade[::-1]
            x = np.concatenate(
                (x[:point], np.zeros(round(gap * RATE / 1000)), x[point:])
            )
    samples = np.zeros((len(x), 2), "float32")
    samples[:, 1] = x * gain
    active = np.flatnonzero(abs(x) > 0.05 * abs(x).max())
    meta = {
        "source": hashlib.sha256(path.read_bytes()).hexdigest(),
        "speed": speed,
        "mode": mode,
        "gain": gain,
        "gap": gap,
        "split": split,
        "frames": len(x),
        "trim_frames": offset,
        "span_ms": [
            round(i * 1000 / RATE, 3) for i in (int(active[0]), int(active[-1]))
        ],
        "stimulus": hashlib.sha256(samples.tobytes()).hexdigest(),
    }
    return samples, meta


class Player:
    """Timestamp estimated DAC delivery in the same monotonic clock as the USB trace."""

    def __init__(self, device, audio):
        import sounddevice as sd

        self.first = None
        self.status = []
        self.cursor = 0
        self.audio = audio
        self.stream = sd.OutputStream(
            device=device,
            samplerate=RATE,
            channels=2,
            dtype="float32",
            callback=self.callback,
            latency="low",
        )

    def callback(self, out, frames, stamp, status):
        if self.first is None:
            self.first = (
                time.perf_counter() + stamp.outputBufferDacTime - stamp.currentTime
            )
        if status:
            self.status.append(str(status))
        chunk = self.audio[self.cursor : self.cursor + frames]
        out.fill(0)
        out[: len(chunk)] = chunk
        self.cursor += len(chunk)

    def close(self):
        self.stream.abort()
        self.stream.close()
