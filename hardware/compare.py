"""Paired, final-take-only bench. Optional companion to the Voice Lab replay workers."""

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import stimulus
from adapter import connected
from bench import save_csv, trial
from device import ROOT, Device, catalog

DEFAULT_STORES = [
    ROOT.parent / ("VRU Recordings" + s) for s in ("", " - Junior", " - Explorer")
]


def setup(replay, stores):
    lists, keys, cases, shared = replay.dataset(ROOT / "runtime/catalog.json", stores)
    words, sets = catalog()
    final = [t for t in cases if t[-1] == "final" and t[1] in shared]
    if len(final) != len(stores) * len(shared) or not shared:
        raise ValueError("Incomplete overlap")
    for target in shared:
        if len({t[3] for t in final if t[1] == target}) != 1:
            raise ValueError(f"Different dictionaries across speakers for {target}")
    for sid, ids in sets.items():
        if [words[i]["prompt"] for i in ids] != keys[sid]:
            raise ValueError(f"Catalog mismatch {sid}")
    return (
        lists,
        keys,
        sorted(final, key=lambda t: (t[3], t[0], t[2].parent.name)),
        words,
        sets,
    )


def run(replay, a):
    _, _, final, words, sets = setup(replay, a.store)
    directory = a.directory or ROOT / "runtime/hardware" / datetime.now().strftime(
        "paired-%Y%m%d-%H%M%S"
    )
    directory.mkdir(parents=True, exist_ok=True)
    print(directory, flush=True)
    tasks = []
    for speaker, name, wav, sid, _ in final:
        sound, meta = stimulus.prepare(wav, a.mode, a.gain)
        limit = max(2900, round(len(sound) / 48) + 1800)
        tasks.append((speaker, name, sid, sound, meta, limit))
    schedule = []
    for pass_id in (1, 2):
        for i in range(len(tasks)) if pass_id == 1 else reversed(range(len(tasks))):
            speaker, name, sid, _, meta, limit = tasks[i]
            schedule.append(
                dict(
                    index=i,
                    speaker=speaker,
                    prompt=name,
                    sid=sid,
                    pass_id=pass_id,
                    limit=limit,
                    lead=400,
                    **meta,
                )
            )
    manifest = directory / "schedule.json"
    if manifest.exists() and json.loads(manifest.read_text()) != schedule:
        raise ValueError("The local stimuli or schedule changed")
    manifest.write_text(json.dumps(schedule, indent=1))
    if a.check:
        print("Prepared", len(schedule), "trials. No device or playback.")
        return
    output = stimulus.output(a.output)
    rows = (
        [json.loads(t) for t in (directory / "scores.jsonl").read_text().splitlines()]
        if (directory / "scores.jsonl").exists()
        else []
    )
    for n, row in enumerate(rows):
        if row["trial"] != n + 1 or any(row[k] != v for k, v in schedule[n].items()):
            raise ValueError("Resume mismatch")
    if len(rows) == len(schedule):
        print("Complete")
        return
    capture = directory / f"part-{len(rows):03d}"
    capture.mkdir(exist_ok=True)
    trace = capture / "events.jsonl"
    if trace.exists():
        capture = directory / f"part-{len(rows):03d}-{time.time_ns()}"
        capture.mkdir()
        trace = capture / "events.jsonl"
    with (
        trace.open("x", encoding="utf8", buffering=1) as log,
        (directory / "scores.jsonl").open("a", encoding="utf8", buffering=1) as results,
        connected() as adapter,
    ):
        d = Device(adapter, log)
        d.find()
        d.state()
        d.event("session", device=a.output)
        d.init()
        previous = None
        try:
            for n in range(len(rows), len(schedule)):
                item = schedule[n]
                speaker, name, sid, sound, meta, limit = tasks[item["index"]]
                if previous != sid:
                    d.trial = None
                    d.load([words[i] for i in sets[sid]])
                    previous = sid
                d.trial = n + 1
                d.event("paired", speaker=speaker, sid=sid, pass_id=item["pass_id"])
                row = trial(d, name, sound, meta, item, output)
                row.update(item)
                results.write(json.dumps(row) + "\n")
                rows.append(row)
                print(
                    n + 1,
                    speaker,
                    name,
                    row["first"] or row["outcome"],
                    row.get("level"),
                    row.get("audio_errors"),
                    flush=True,
                )
                time.sleep(0.23)
        finally:
            d.stop()
    save_csv(directory / "device.csv", rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--store", type=Path, action="append")
    p.add_argument("--directory", type=Path)
    p.add_argument("--replay", type=Path, default=Path(__file__).resolve().parent)
    p.add_argument("--gain", type=float, default=0.35)
    p.add_argument("--mode", choices=["plain", "focus"], default="plain")
    p.add_argument("--output", default=stimulus.DEFAULT_DEVICE)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    a.store = a.store or DEFAULT_STORES
    sys.path.insert(0, str(a.replay.resolve()))
    import replay

    run(replay, a)


if __name__ == "__main__":
    main()
