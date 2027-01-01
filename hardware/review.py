"""Offline audit of logged transport, dictionary order, rankings and timing."""

import argparse
import json
from pathlib import Path

from device import catalog, encode, mask_bytes, wire


def check(value, message):
    if not value:
        raise ValueError(message)


def audit(path):
    words, sets = catalog()
    ids = []
    seen = []
    responses = []
    reports = []
    packets = 0
    uploaded = 0
    masked = None
    active = False
    port = None
    pending = bytearray()
    previous = 0
    loading = False
    last_state = None
    full = []
    with (path / "events.jsonl").open(encoding="utf8") as f:
        for seq, line in enumerate(f, 1):
            r = json.loads(line)
            kind = r["kind"]
            check(r["seq"] == seq and r["ms"] >= previous, f"Event ordering at {seq}")
            previous = r["ms"]
            if kind in ("error", "fault"):
                raise ValueError(f"Session error at {seq}: {r}")
            if kind == "adapter":
                port = r["port"]
            elif kind == "load":
                check(
                    not pending and not active and not loading,
                    "Load during active transfer",
                )
                loading = True
                ids = r["ids"]
                uploaded = 0
                masked = None
            elif kind == "loaded":
                check(
                    uploaded == len(ids) == r["count"] and not pending,
                    "Incomplete dictionary",
                )
                loading = False
                seen.append(ids)
            elif kind == "full":
                check(
                    loading and last_state == 256 and uploaded == r["slot"] + 1,
                    "Unexpected capacity error",
                )
                loading = False
                cost = sum(int(words[i]["count"]) + 1 for i in ids[: r["slot"]])
                full.append(
                    (r["slot"], cost, cost + 1 + int(words[ids[r["slot"]]]["count"]))
                )
            elif kind == "paired":
                check(ids == sets[r["sid"]], "Incorrect active dictionary")
            elif kind == "mask":
                masked = r["enabled"]
                check(
                    mask_bytes(len(ids), masked) == bytes.fromhex(r["payload"]),
                    "Unexpected mask encoding",
                )
            elif kind == "bus":
                if port is None and r["flag"] & 128:
                    continue  # empty socket during discovery
                check(r["flag"] == r["expected"], f"Bad transport flag at {seq}")
                tx, rx = bytes.fromhex(r["tx"]), bytes.fromhex(r["rx"])
                wire.packet(f"{len(tx):02x}.{r['expected']:02x}.{r['tx']}.{r['rx']}")
                packets += 1
                if tx[0] == 10:
                    pending.extend(tx[3:])
                    if masked is not None and len(pending) == 40:
                        check(
                            pending == mask_bytes(len(ids), masked), "Mask bytes differ"
                        )
                        pending.clear()
                    elif len(pending) == 80:
                        check(
                            pending == encode(words[ids[uploaded]]),
                            "Registration mismatch",
                        )
                        uploaded += 1
                        pending.clear()
                elif tx[0] == 11:
                    last_state = int.from_bytes(rx[:2], "little")
                elif tx[0] == 12 and tx[3:] == bytes.fromhex("05000000"):
                    check(
                        not active and not pending and uploaded == len(ids),
                        "Unexpected listen",
                    )
                    active = True
                elif tx[0] == 12 and tx[3:] == bytes.fromhex("00000700"):
                    check(active, "Stop without start")
                    active = False
                elif tx[0] == 9:
                    check(active, "Read without start")
                    active = False
                    responses.append(wire.result(rx))
            elif kind == "summary":
                row = r["report"]
                valid = []
                if "ranks" in row:
                    check(bool(responses), "Missing wire result")
                    raw = responses.pop(0)
                    check(
                        raw
                        == [
                            row["prefix"],
                            row["warning"],
                            row["count"],
                            row["level"],
                            row["relative"],
                            row["duration"],
                            *[
                                v
                                for p in row["ranks"]
                                for v in (p["slot"], p["distance"])
                            ],
                            row["trailer"],
                        ],
                        "Decoded result differs from wire",
                    )
                    valid = row["ranks"][: row["count"]]
                    for p in valid:
                        s = p["slot"]
                        check(
                            s < len(ids) and p["id"] == str(ids[s]),
                            "Invalid valid slot",
                        )
                        check(masked is None or s in masked, "Excluded slot returned")
                check(not active, "Unfinished listen")
                rank = next(
                    (
                        i + 1
                        for i, p in enumerate(valid)
                        if p["prompt"] == row["prompt"]
                    ),
                    None,
                )
                delay = None
                if valid and "dac_ms" in row:
                    delay = round(
                        row["states"][-1][0] - row["dac_ms"] - row["frames"] / 48
                    )
                reports.append((row, rank, delay))
    check(
        not pending
        and not responses
        and not active
        and not loading
        and port is not None,
        "Interrupted capture",
    )
    exact = sum(v in sets.values() for v in seen)
    return packets, seen, exact, reports, full


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    for path in parser.parse_args().runs:
        packets, seen, exact, rows, full = audit(path)
        print(
            f"{path.name}: {packets} checked transactions, {len(seen)} loads ({exact} exact NPGE), {sum(map(len, seen))} slots"
        )
        for slot, cost, attempted in full:
            print(f"Full at slot {slot}, cost {cost} before, {attempted} attempted")
        if rows:
            print(
                "Trial | prompt | gap | states | first or outcome | target rank | level | reported ms | ready minus WAV end (ms)"
            )
        for r, rank, delay in rows:
            print(
                r["trial"],
                r["prompt"],
                r.get("gap"),
                [v for _, v in r["states"]],
                r["first"] or r["outcome"],
                rank,
                r.get("level"),
                r.get("duration"),
                delay,
                sep=" | ",
            )
            if r.get("audio_errors"):
                print("  Playback warning:", r["audio_errors"])


if __name__ == "__main__":
    main()
