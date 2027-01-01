"""Standalone physical US VRU bench. See hardware/README.md."""

import argparse
import csv
import json
import time
from datetime import datetime
from pathlib import Path

import stimulus
from adapter import TransportError, connected
from device import ROOT, Device, FullDictionary, catalog


def parse():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "command",
        choices=["probe", "load", "run", "resume", "capacity", "boundary"],
        nargs="?",
        default="probe",
    )
    p.add_argument("--outputs", action="store_true")
    p.add_argument("--output", default=stimulus.DEFAULT_DEVICE)
    p.add_argument("--store", type=Path, default=ROOT.parent / "VRU Recordings")
    p.add_argument(
        "--prompts",
        default="silence,pikachu,thunder,thunderbolt",
        help="Comma-separated recording folder suffixes, silence, or a custom WAV using --wav",
    )
    p.add_argument("--wav", type=Path, help="Override source for a single named prompt")
    p.add_argument("--set", type=int, default=0)
    p.add_argument(
        "--all-sets",
        action="store_true",
        help="Load every NPGE dictionary without playback",
    )
    p.add_argument(
        "--ids", help="Override dictionary with comma-separated row IDs in slot order"
    )
    p.add_argument("--enable", help="Experimental mask, comma-separated slot indices")
    p.add_argument("--mode", choices=["plain", "focus"], default="plain")
    p.add_argument(
        "--gain", type=float, default=0.35, help="Digital playback gain up to 0.95"
    )
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--split", type=float, help="Split position in original WAV (ms)")
    p.add_argument("--gaps", help="Comma-separated pauses in ms to insert at --split")
    p.add_argument("--repeat", type=int, default=1)
    p.add_argument(
        "--lead", type=int, default=400, help="Wait after arming before playback (ms)"
    )
    p.add_argument(
        "--limit", type=int, default=3200, help="Stop after this many ms from START"
    )
    p.add_argument(
        "--rest", type=int, default=350, help="Minimum extra time between trials (ms)"
    )
    p.add_argument("--plan", type=Path, help="Local JSON array of trial overrides")
    args = p.parse_args()
    if args.outputs:
        import sounddevice as sd

        for d in sd.query_devices():
            if (
                d["max_output_channels"] >= 2
                and sd.query_hostapis(d["hostapi"])["name"] == "Windows WASAPI"
            ):
                print(d["name"])
        p.exit()
    if args.plan and args.command != "run":
        p.error("--plan requires run")
    if args.all_sets and (args.command != "load" or args.ids or args.enable):
        p.error("--all-sets requires load without --ids or --enable")
    if args.command == "capacity" and (not args.ids or args.enable):
        p.error("capacity needs --ids and no mask")
    return args


def numbers(value):
    return [int(t) for t in value.split(",")] if isinstance(value, str) else value


def schedule(a, words, sets):
    cases = json.loads(a.plan.read_text(encoding="utf-8-sig")) if a.plan else [{}]
    if a.all_sets:
        cases = [{"set": i} for i in sorted(sets)]
    if a.command == "capacity":
        cases = [{"ids": [i] * 255} for i in numbers(a.ids)]
    if a.command == "boundary":
        cases = [
            {"ids": ids}
            for ids in [
                [58] * 113 + [108],
                [58] * 113 + [39],
                [58] * 113 + [41],
                [39] + [58] * 113,
                [108] * 249 + [45],
            ]
        ]
    if not isinstance(cases, list) or not cases or not 1 <= a.repeat <= 100:
        raise ValueError("Expected a nonempty plan and 1..100 repetitions")
    for case in cases:
        if set(case) - {
            "ids",
            "set",
            "enable",
            "prompts",
            "mode",
            "gain",
            "speed",
            "lead",
            "limit",
            "rest",
            "split",
            "gaps",
        }:
            raise ValueError(f"Unknown plan keys in {case}")
        c = {**vars(a), **case}
        ids = numbers(c["ids"]) if c["ids"] is not None else sets[c["set"]]
        if not 1 <= len(ids) <= 255 or any(i not in words for i in ids):
            raise ValueError("Invalid dictionary")
        enabled = numbers(c["enable"])
        if enabled is not None and any(i < 0 or i >= len(ids) for i in enabled):
            raise ValueError("Bad mask")
        if not 0 <= c["lead"] < c["limit"] <= 30000 or not 0 <= c["rest"] <= 60000:
            raise ValueError("Invalid timing")
        prompts = c["prompts"].split(",") if a.command == "run" else ["load"]
        gaps = numbers(c["gaps"]) if c["gaps"] is not None else [None]
        if (a.wav or c["gaps"] is not None) and len(prompts) != 1:
            raise ValueError("Specify one prompt with --wav or --gaps")
        for name in prompts:
            if not name:
                raise ValueError("Empty prompt")
            for gap in gaps:
                audio, meta = None, {}
                if name not in ("silence", "load"):
                    path = a.wav or stimulus.latest(a.store, name)
                    audio, meta = stimulus.prepare(
                        path, c["mode"], c["gain"], c["speed"], gap, c["split"]
                    )
                yield ids, enabled, name, audio, meta, c


def trial(d, name, audio, meta, settings, output):
    lead, limit = settings["lead"], settings["limit"]
    info = dict(prompt=name, lead=lead, limit=limit, **meta)
    d.event("trial", **info)
    player = stimulus.Player(output, audio) if audio is not None else None
    transitions = []
    result = {}
    try:
        state = d.arm()
        t = d.ms()
        played = False
        while True:
            if state is not None:
                transitions.append([round(d.ms() - t, 2), state])
                d.event("status", state=state)
                if state & 0xFF00:
                    raise TransportError(f"Unexpected state {state:04x}")
                if (state & 7) in (0, 7):
                    result = d.read()
                    d.event("result", **result)
                    break
            elapsed = d.ms() - t
            if elapsed >= limit:
                d.event("deadline")
                d.stop()
                break
            if player and not played and elapsed >= lead:
                d.event("play")
                player.stream.start()
                played = True
            time.sleep(0.006)
            state = None if d.info() & 1 else d.state()
        if player and played:
            # Finish the stimulus even if the device identified the first fragment early.
            end = time.monotonic() + len(audio) / stimulus.RATE + 0.5
            while player.cursor < len(audio) and time.monotonic() < end:
                time.sleep(0.005)
            time.sleep(0.04)
            if player.first is None or player.cursor != len(audio):
                raise RuntimeError("Playback incomplete")
            info.update(
                dac_ms=round((player.first - d.start) * 1000 - t, 2),
                audio_errors=player.status,
            )
    finally:
        try:
            if player:
                player.close()
        finally:
            d.stop()
    ranks = result.get("ranks", [])
    top = ranks[0] if ranks and result["count"] and ranks[0]["slot"] != 32767 else {}
    outcome = (
        ("result" if top else "empty")
        if result
        else (
            "cancel/stop" if any((v & 7) == 3 for _, v in transitions) else "host stop"
        )
    )
    if "dac_ms" in info:
        info["end_delta_ms"] = (
            round(
                transitions[-1][0]
                - info["dac_ms"]
                - info["frames"] * 1000 / stimulus.RATE,
                2,
            )
            if result
            else None
        )
    report = dict(
        trial=d.trial,
        **info,
        start=t,
        states=transitions,
        outcome=outcome,
        first=top.get("label"),
        distance=top.get("distance"),
        **result,
    )
    d.event("summary", report=report)
    return report


def save_csv(path, rows):
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, keys)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    k: json.dumps(v) if isinstance(v, (dict, list)) else v
                    for k, v in row.items()
                }
            )


def main():
    a = parse()
    tasks = []
    output = None
    if a.command in ("load", "run", "capacity", "boundary"):
        words, sets = catalog()
        tasks = list(schedule(a, words, sets))
        if any(task[3] is not None for task in tasks):
            output = stimulus.output(a.output)
    directory = ROOT / "runtime/hardware" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    directory.mkdir(parents=True)
    print("Local results:", directory, flush=True)
    reports = []
    with (
        (directory / "events.jsonl").open("w", encoding="utf8", buffering=1) as log,
        connected() as adapter,
    ):
        if a.command == "resume":
            return
        d = Device(adapter, log)
        d.find()
        early = d.state()
        print(
            f"Raphnet {adapter.version}, socket {d.port + 1}, early status {early:04X}",
            flush=True,
        )
        if not tasks:
            return
        d.event(
            "session", device=a.output if output is not None else None, repeat=a.repeat
        )
        previous = None
        try:
            d.init()
            for _ in range(a.repeat):
                for ids, enabled, name, audio, meta, c in tasks:
                    if previous != (ids, enabled) or name == "load":
                        d.trial = None
                        try:
                            d.load([words[i] for i in ids])
                        except FullDictionary:
                            if a.command not in ("capacity", "boundary"):
                                raise
                        if a.command in ("capacity", "boundary"):
                            cost = sum(1 + int(w["count"]) for w in d.words)
                            predicted = 0
                            total = 0
                            for i in ids:
                                total += 1 + int(words[i]["count"])
                                if total > 2496:
                                    break
                                predicted += 1
                            print(
                                f"Row {ids[0]}, final request {ids[-1]}: {len(d.words)}/{len(ids)} registered, cost {cost}, predicted count {predicted}",
                                flush=True,
                            )
                            if predicted != len(d.words):
                                raise RuntimeError(
                                    "Device differed from the 2496-unit hypothesis"
                                )
                            continue
                        if enabled is not None:
                            d.mask(enabled)
                        previous = ids, enabled
                        print(f"Loaded {len(ids)} records, mask {enabled}", flush=True)
                    if name == "load":
                        continue
                    d.trial = len(reports) + 1
                    row = trial(d, name, audio, meta, c, output)
                    row.update(ids=ids, enabled=enabled, rest=c["rest"])
                    reports.append(row)
                    save_csv(directory / "trials.csv", reports)
                    print(
                        d.trial,
                        name,
                        row.get("gap", ""),
                        [s for _, s in row["states"]],
                        row["outcome"],
                        row["first"],
                        "distance",
                        row["distance"],
                        "level",
                        row.get("level"),
                        "flags",
                        row.get("warning"),
                        flush=True,
                    )
                    time.sleep(c["rest"] / 1000)
        except BaseException as error:
            d.event("error", message=str(error))
            raise
        finally:
            d.stop()


if __name__ == "__main__":
    main()
