"""Low-level left-channel signal check. Digital gain does not verify electrical compatibility."""

import argparse
import hashlib
import time
from datetime import datetime

import numpy as np
import stimulus
from adapter import connected
from bench import save_csv, trial
from device import ROOT, Device, catalog


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--play-left", action="store_true", required=True)
    p.add_argument("--max-dbfs", type=int, choices=range(-60, -29, 6), default=-60)
    args = p.parse_args()
    directory = (
        ROOT / "runtime/hardware" / datetime.now().strftime("left-%Y%m%d-%H%M%S-%f")
    )
    directory.mkdir(parents=True)
    print(directory, flush=True)
    words, sets = catalog()
    path = stimulus.latest(ROOT.parent / "VRU Recordings", "pikachu")
    output = stimulus.output(stimulus.DEFAULT_DEVICE)
    rows = []
    with (
        (directory / "events.jsonl").open("x", encoding="utf-8", buffering=1) as log,
        connected() as adapter,
    ):
        d = Device(adapter, log)
        d.find()
        d.state()
        d.event(
            "session",
            device=stimulus.DEFAULT_DEVICE,
            channel="left",
            max_dbfs=args.max_dbfs,
        )
        d.init()
        d.load([words[i] for i in sets[0]])
        try:
            for db in [None, *range(-60, args.max_dbfs + 1, 6)]:
                d.trial = len(rows) + 1
                samples = None
                meta = {}
                if db is not None:
                    gain = 10 ** (db / 20)
                    source, meta = stimulus.prepare(path, "plain", gain)
                    samples = source[:, ::-1].copy()
                    if (
                        np.any(samples[:, 1])
                        or not 0 < np.abs(samples[:, 0]).max() <= gain * 1.00001
                    ):
                        raise ValueError("Unexpected channel or peak")
                    meta.update(
                        channel="left",
                        dbfs=db,
                        stimulus=hashlib.sha256(samples.tobytes()).hexdigest(),
                    )
                row = trial(
                    d,
                    "silence" if db is None else "pikachu",
                    samples,
                    meta,
                    {"lead": 400, "limit": 1500 if db is None else 2400},
                    output,
                )
                rows.append(row)
                save_csv(directory / "trials.csv", rows)
                print(
                    db,
                    row["states"],
                    row["outcome"],
                    row["first"],
                    row.get("level"),
                    row.get("warning"),
                    row.get("audio_errors"),
                    flush=True,
                )
                if (
                    "level" in row
                    or row.get("audio_errors")
                    or (db is None and len(row["states"]) != 1)
                ):
                    break
                time.sleep(0.3)
        finally:
            d.stop()


if __name__ == "__main__":
    main()
