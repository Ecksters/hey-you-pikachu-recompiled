"""Audit both physical passes and the three replay workers. Write a private local report."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from statistics import median

from bench import save_csv
from device import catalog
from review import audit, check
from software import digest


def load(directory):
    manifest = directory / "schedule.json"
    schedule = json.loads(manifest.read_text())
    device = [
        json.loads(s) for s in (directory / "scores.jsonl").read_text().splitlines()
    ]
    check(len(device) == len(schedule), "Physical run incomplete")
    packets = 0
    audited = {}
    for part in sorted(directory.glob("part-*")):
        checked, _, _, rows, _ = audit(part)
        packets += checked
        for r, _, _ in rows:
            check(r["trial"] not in audited, "Repeated device trial")
            audited[r["trial"]] = r
    check(len(audited) == len(schedule), "Incomplete event audit")
    _, sets = catalog()
    expected = []
    patterns = {}
    for n, (r, item) in enumerate(zip(device, schedule, strict=True), 1):
        check(
            r["trial"] == n and all(r[k] == v for k, v in item.items()),
            "Manifest mismatch",
        )
        check(
            all(r[k] == v for k, v in audited[n].items()), "Inconsistent device summary"
        )
        signature = tuple(
            item[k]
            for k in ("source", "stimulus", "sid", "speaker", "prompt", "lead", "limit")
        )
        check(
            patterns.setdefault(item["index"], signature) == signature,
            "Second pass changed",
        )
        valid = r.get("ranks", [])[: r.get("count", 0)]
        for p in valid:
            check(sets[r["sid"]][p["slot"]] == int(p["id"]), "Wrong set")
        ranks = [p["prompt"] for p in valid]
        expected.append(
            {
                "id": r["index"],
                "speaker": r["speaker"],
                "target": r["prompt"],
                "sid": r["sid"],
                "pass_id": r["pass_id"],
                "device": ranks[0] if ranks else None,
                "rank": ranks.index(r["prompt"]) + 1 if r["prompt"] in ranks else None,
                "choices": ranks,
                "level": r.get("level"),
                "distance": r["distance"],
                "warning": r.get("warning"),
                "outcome": r["outcome"],
                "status": [s for _, s in r["states"]],
                "issues": r.get("audio_errors", ["no playback"]),
            }
        )
    for engine in ("Zipformer", "Whisper", "Redux"):
        result = json.loads((directory / (engine + ".json")).read_text())
        check(result["schedule"] == digest(manifest), "Unmatched software replay")
        for signal in ("playback", "source"):
            for r, answer in zip(expected, result[signal], strict=True):
                r[engine + "_" + signal] = answer["choice"]
    return expected, packets


def group(rows):
    pairs = {}
    for r in rows:
        p = pairs.setdefault(r["id"], {})
        check(r["pass_id"] not in p, "Duplicate pass")
        p[r["pass_id"]] = r
    for p in pairs.values():
        check(
            set(p) == {1, 2}
            and all(p[1][k] == p[2][k] for k in ("speaker", "target", "sid")),
            "Unpaired records",
        )
    return [(p[1], p[2]) for p in pairs.values()]


def summary(rows, key):
    pairs = group(rows)
    hits = sum(r[key] == r["target"] for r in rows)
    miss = sum(r[key] is None for r in rows)
    consistent = sum(a[key] == b[key] for a, b in pairs)
    repeated = sum(a[key] == b[key] == a["target"] for a, b in pairs)
    refused = sum(a[key] is None and b[key] is None for a, b in pairs)
    return {
        "engine": key,
        "n": len(rows),
        "correct": hits,
        "wrong": len(rows) - miss - hits,
        "none": miss,
        "pairs": len(pairs),
        "correct_twice": repeated,
        "same_wrong": consistent - repeated - refused,
        "none_twice": refused,
        "changed": len(pairs) - consistent,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("--labels", nargs="+", default=[])
    args = p.parse_args()
    d = args.directory
    rows, packets = load(d)
    keys = ["device"] + [
        engine + "_" + kind
        for kind in ("playback", "source")
        for engine in ("Zipformer", "Whisper", "Redux")
    ]
    totals = []
    for who in [0] + sorted({r["speaker"] for r in rows}):
        subset = [r for r in rows if not who or r["speaker"] == who]
        for k in keys:
            totals.append(dict(speaker=who, **summary(subset, k)))
            if not who:
                print(totals[-1])
    levels = [r["level"] for r in rows if r["level"] is not None]
    details = {
        "packets": packets,
        "valid_target": sum(r["rank"] is not None for r in rows),
        "audio_issues": sum(bool(r["issues"]) for r in rows),
        "outcomes": dict(Counter(r["outcome"] for r in rows)),
        "low": sum(v < 200 for v in levels),
        "at_least_200": sum(v >= 200 for v in levels),
        "median": median(levels) if levels else None,
        "correct_at_least_200": sum(
            (r["level"] or 0) >= 200 and r["device"] == r["target"] for r in rows
        ),
    }
    print(details)
    stages = []
    controls = d / "processing.csv"
    if controls.exists():
        with controls.open(encoding="utf8") as source:
            stages = list(csv.DictReader(source))
        pairs = group(rows)
        check(len(stages) == len(pairs), "Missing processing controls")
        for case, (r, _) in zip(stages, pairs, strict=True):
            check(
                int(case["speaker"]) == r["speaker"] and case["prompt"] == r["target"],
                "Mismatched processing control",
            )
            for tag, k in (
                ("original", "Zipformer_source"),
                ("focus", "Zipformer_playback"),
            ):
                check(
                    case[tag] == str(r[k] == r["target"]), "Mismatched control outcome"
                )
    save_csv(d / "comparison.csv", rows)
    save_csv(d / "totals.csv", totals)
    payload = json.dumps(
        {"rows": rows, "totals": totals, "details": details, "stages": stages},
        ensure_ascii=False,
    ).replace("<", r"\u003c")
    template = Path(__file__).with_name("report.html").read_text(encoding="utf8")
    focused = all(
        r["mode"] == "focus" for r in json.loads((d / "schedule.json").read_text())
    )
    processing = (
        "The playback signal was trimmed, high-pass filtered, dynamically compressed and level adjusted for this setup."
        if focused
        else "The playback signal was trimmed and level adjusted for this setup."
    )
    template = template.replace("%%PROCESSING%%", processing).replace(
        "%%LABELS%%", json.dumps(args.labels).replace("<", r"\u003c")
    )
    (d / "index.html").write_text(
        template.replace("%%RESULTS%%", payload), encoding="utf8"
    )


if __name__ == "__main__":
    main()
