"""Silent Windows NPGE title probe using the recomp's control channel and SDL disk audio."""

import argparse
import csv
import os
import shutil
import struct
import subprocess
import time
import wave
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
EXE = "HeyYouPikachuRecompiled.exe"


def capture(app, out, clip, hold, lead, gap):
    ctl = out / "control.txt"
    ctl.write_bytes(b"")
    raw = out / "input.f32"
    with wave.open(str(clip), "rb") as f:
        assert (f.getnchannels(), f.getsampwidth(), f.getframerate()) == (1, 2, 16000)
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype("<f4") / 32768
    if gap is not None:
        import json

        import stimulus
        from scipy.signal import resample_poly

        audio, meta = stimulus.prepare(clip, "focus", 0.88, gap=gap, split=510)
        (out / "stimulus.json").write_text(json.dumps(meta))
        x = resample_poly(audio[:, 1], 1, 3).astype("<f4")
    np.pad(x, (int((1 + lead) * 16000), int((hold + 15) * 16000))).tofile(raw)
    env = dict(
        os.environ,
        HYP_CONTROL=str(ctl),
        HYP_TRACE="1",
        SDL_AUDIODRIVER="disk",
        SDL_DISKAUDIOFILE="NUL",
        SDL_DISKAUDIOFILEIN=str(raw),
    )

    def send(line):
        with ctl.open("ab") as f:
            f.write((line + "\n").encode())

    prefix = out / "sample"
    stamp = prefix.with_suffix(".txt")
    dump = prefix.with_suffix(".rdram")
    with (
        (out / "run.log").open("wb") as log,
        (out / "samples.csv").open("w", newline="") as table,
    ):
        rows = csv.writer(table)
        rows.writerow(["elapsed", "status", "mode", "scale", "anim", "dt", "shot"])
        child = subprocess.Popen(
            [str(app / EXE)],
            cwd=app,
            env=env,
            stdout=log,
            stderr=log,
            stdin=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        try:
            time.sleep(13)
            send("press start")
            time.sleep(10)
            send("micreopen")
            time.sleep(1)
            start = time.monotonic()
            send(f"press z {hold}")
            i = 0
            while time.monotonic() - start < hold + 2:
                if child.poll() is not None:
                    raise RuntimeError("game exited, see run.log")
                stamp.unlink(missing_ok=True)
                shot = out / f"f{i:03d}.ppm"
                sent = time.monotonic()
                send(f"fbshot {shot}\nsnapshot {prefix}")
                while not stamp.exists() and time.monotonic() - sent < 0.5:
                    time.sleep(0.004)
                if stamp.exists():
                    with dump.open("rb") as ram:

                        def read(addr, fmt="i"):
                            ram.seek(addr)
                            return struct.unpack("<" + fmt, ram.read(4))[0]

                        data = [
                            read(0xF8AC4),
                            read(0xF01EC),
                            round(read(0xF01F0, "f"), 5),
                            read(0xF01E0, "f"),
                            round(read(0xAE4E4, "f"), 5),
                        ]
                    row = [round(sent - start, 3), *data, shot.stem]
                    rows.writerow(row)
                    print(*row, flush=True)
                i += 1
                time.sleep(max(0, 0.095 - (time.monotonic() - sent)))
            send("quit")
            child.wait(timeout=8)
        finally:
            if child.poll() is None:
                child.terminate()
                child.wait()
    for shot in out.glob("*.ppm"):
        with Image.open(shot) as img:
            img.save(shot.with_suffix(".png"))
        shot.unlink()
    voice = app / "data/voice.log"
    if voice.exists():
        shutil.copy2(voice, out / "voice.log")
        print(voice.read_text(errors="replace")[-1700:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clip", type=Path)
    parser.add_argument(
        "--app", type=Path, default=ROOT.parent / "HeyYouPikachuRecompiled"
    )
    parser.add_argument("--hold", type=float, default=3.7)
    parser.add_argument("--lead", type=float, default=0.6)
    parser.add_argument("--focus-gap", type=int, choices=[0, 200, 400, 420, 450, 600])
    args = parser.parse_args()
    out = ROOT / "runtime/hardware" / datetime.now().strftime("bubble-%Y%m%d-%H%M%S-%f")
    out.mkdir(parents=True)
    print(out, flush=True)
    app = shutil.copytree(args.app, out / "app", ignore=shutil.ignore_patterns("*.log"))
    capture(app, out, args.clip, args.hold, args.lead, args.focus_gap)
