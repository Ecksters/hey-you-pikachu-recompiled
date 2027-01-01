"""Replay the locked schedule both from the source files and the headphone signal."""

import argparse
import hashlib
import json
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
import stimulus
from compare import DEFAULT_STORES, setup
from device import ROOT
from scipy.signal import resample_poly


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def replay_software(a, replay):
    manifest = a.directory / "schedule.json"
    schedule = json.loads(manifest.read_text())
    lists, keys, final, _, _ = setup(replay, a.store or DEFAULT_STORES)
    clean = []
    transformed = []
    with tempfile.TemporaryDirectory() as tmp:
        for item in schedule:
            i = item["index"]
            case = final[i]
            speaker, name, source, sid, kind = case
            if (speaker, name, sid) != (item["speaker"], item["prompt"], item["sid"]):
                raise ValueError("Changed speaker order, prompt or dictionary")
            sound, meta = stimulus.prepare(source, item["mode"], item["gain"])
            if any(item[k] != v for k, v in meta.items()):
                raise ValueError(f"Stimulus mismatch at {i}")
            # Exact digital right channel before the hardware output. Standard worker input is 16 kHz.
            samples = resample_poly(sound[:, 1].astype("float64"), 1, 3)
            pcm = np.rint(samples * 32768).clip(-32768, 32767).astype("<i2")
            name16 = Path(tmp) / f"{i}.wav"
            with wave.open(str(name16), "wb") as f:
                f.setparams((1, 2, 16000, 0, "NONE", ""))
                f.writeframes(pcm.tobytes())
            clean.append(case)
            transformed.append((speaker, name, name16, sid, kind))
        cases = clean + transformed
        for engine, cmd in [
            ("Zipformer", a.zipformer),
            ("Redux", a.redux),
            ("Whisper", a.whisper),
        ]:
            if not cmd:
                continue
            print(f"Running {engine} on {len(cases)} trials", flush=True)
            cmd = [p.resolve() for p in cmd]
            if engine == "Zipformer":
                slots = replay.zipformer(cmd, lists, cases)
            else:
                slots = replay.baseline(cmd, replay.requests(lists, cases))
            answers = []
            for case, slot in zip(cases, slots, strict=True):
                sid = case[3]
                if not -1 <= slot < len(keys[sid]):
                    raise ValueError(f"Invalid slot {slot}")
                answers.append(
                    {"slot": slot, "choice": None if slot < 0 else keys[sid][slot]}
                )
            model = cmd[1]
            hashes = {
                p.name: digest(p)
                for p in (sorted(model.iterdir()) if model.is_dir() else [model])
                if p.is_file()
            }
            out = {
                "schedule": digest(manifest),
                "worker": digest(cmd[0]),
                "model": hashes,
                "source": answers[: len(clean)],
                "playback": answers[len(clean) :],
            }
            (a.directory / (engine + ".json")).write_text(json.dumps(out, indent=1))
            for key in ("source", "playback"):
                print(
                    engine,
                    key,
                    sum(
                        s["prompt"] == r["choice"]
                        for s, r in zip(schedule, out[key], strict=True)
                    ),
                    flush=True,
                )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("--replay", type=Path, default=Path(__file__).resolve().parent)
    p.add_argument("--store", type=Path, action="append")
    p.add_argument("--whisper", nargs=2, type=Path)
    p.add_argument("--redux", nargs=2, type=Path)
    p.add_argument(
        "--zipformer",
        nargs=2,
        type=Path,
        default=[ROOT / "runtime/vru_check.exe", ROOT / "runtime/zipformer"],
    )
    a = p.parse_args()
    sys.path.insert(0, str(a.replay.resolve()))
    import replay

    replay_software(a, replay)
