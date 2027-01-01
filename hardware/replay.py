"""Voice Lab final takes and ASR worker I/O, shared with the PR benchmark."""

import array
import json
import os
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path


def display(name):
    # vru.cpp::display_name in the upstream desktop build.
    s = re.sub(r"[0-9]+$", "", name).replace("-", " ")
    if not re.search("[a-z]", s):
        s = "".join(
            c.lower() if i and s[i - 1] != " " and "A" <= c <= "Z" else c
            for i, c in enumerate(s)
        )
    return s


def dataset(catalog, stores):
    data = json.loads(catalog.read_text(encoding="utf-8"))
    entries = data["words"]
    labels = [re.sub(r"\d+$", "", w["name"]).lower() for w in entries]
    names = list(dict.fromkeys(labels))
    sets = [[entries[i] for i in s["word_ids"]] for s in data["sets"]]
    keys = [[labels[i] for i in s["word_ids"]] for s in data["sets"]]
    cases, vocabularies = [], []
    for speaker, folder in enumerate(stores, 1):
        seen = set()
        for directory in sorted(folder.iterdir()):
            if not directory.is_dir():
                continue
            files = sorted(directory.glob("*.wav"))
            if not files:
                continue
            wav = files[-1].resolve()
            report = json.loads(wav.with_suffix(".json").read_text(encoding="utf-8"))
            i, sid, word = report["id"], report["last"], report["name"]
            if names[i] != word or word not in keys[sid]:
                raise ValueError("Store does not match catalog")
            if word in seen:
                raise ValueError("Duplicate prompt directory")
            seen.add(word)
            cases.append((speaker, word, wav, sid, "final"))
        if not seen:
            raise ValueError("Empty store")
        vocabularies.append(seen)
    return sets, keys, cases, set.intersection(*vocabularies)


def requests(sets, cases):
    head = ["\t".join(display(w["name"]) for w in row) for row in sets]
    body = [f"{sid}\t{wav}" for _, _, wav, sid, _ in cases]
    return ("\n".join(head + [""] + body) + "\n").encode()


def baseline(command, payload):
    env = os.environ.copy()
    for key in ("HYP_ASR_PROMPT", "HYP_ASR_AUDIO_CTX"):
        env.pop(key, None)
    return [
        int(i)
        for i in subprocess.check_output(command, input=payload, env=env).splitlines()
    ]


def zipformer(command, sets, cases):
    if sys.byteorder != "little":
        raise RuntimeError("This worker expects little-endian PCM")
    records = ["\t".join("- " + " ".join(w["voice"]) for w in row) for row in sets]
    slots = []
    with (
        tempfile.TemporaryDirectory() as tmp,
        subprocess.Popen(
            [p.resolve() for p in command],
            cwd=tmp,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        ) as worker,
    ):
        for _, _, wav, sid, _ in cases:
            with wave.open(str(wav), "rb") as src:
                if src.getparams()[:3] != (1, 2, 16000) or not src.getnframes():
                    raise ValueError("Expected 16 kHz mono signed PCM16")
                values = array.array("h", src.readframes(src.getnframes()))
            pcm = array.array("f", (v / 32768 for v in values))
            (Path(tmp) / "test.raw").write_bytes(pcm.tobytes())
            worker.stdin.write("test.raw\t" + records[sid] + "\n")
            worker.stdin.flush()
            slots.append(int(worker.stdout.readline().split("\t")[0]))
        worker.stdin.close()
        if worker.wait():
            raise RuntimeError("Zipformer worker failed")
    return slots
