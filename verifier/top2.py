#!/usr/bin/env python3
"""Deterministic Top-2 Distinct-Holder view generator and self-test (Josh #2467).

Runs under `python -I -B` (stdlib only). Reads an append-only `table/history.csv`
ledger for a maximization table (Permutation Codes M(n, d)) and computes:
  Slot #1 (Record)               = best valid non-retracted entry
  Slot #2 (Best by someone else) = best valid entry by a DIFFERENT holder,
                                   skipping self-improvements and retracted rows.
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

STATUS_RANK = {"VERIFIED": 0, "STAGED": 1, "CITED": 2, "OPEN": 3}


def norm_holder(row: dict[str, str]) -> str:
    raw = (row.get("holder_key") or "").strip()
    if not raw:
        orig = (row.get("original_authors") or "").strip()
        sub = (row.get("submitter") or "").strip()
        raw = orig if orig and orig.lower() not in {"none", "see source_comment"} else sub
    return re.sub(r"\s+", " ", raw).strip().lower()


def _param_sort_key(pkey: str) -> tuple[int, int, str]:
    m = re.match(r"^M\((\d+);(\d+)\)$", pkey)
    if m:
        return (int(m.group(1)), int(m.group(2)), pkey)
    return (999999, 999999, pkey)


def compute_top2(
    rows: list[dict[str, str]],
    mode: str = "max",
) -> dict[str, tuple[dict[str, str] | None, dict[str, str] | None]]:
    assert mode in ("max", "min")
    by_param: dict[str, list[dict[str, str]]] = {}
    for r in rows:
        if r.get("record_state") == "RETRACTED" or r.get("status") == "RETRACTED":
            continue
        if r.get("record_state") not in ("ACTIVE", "SUPERSEDED"):
            continue
        by_param.setdefault(r["parameter_key"], []).append(r)

    result: dict[str, tuple[dict[str, str] | None, dict[str, str] | None]] = {}
    for pkey in sorted(by_param, key=_param_sort_key):
        cands = by_param[pkey]

        def sort_key(r: dict[str, str]):
            val = float(r["value"])
            obj = -val if mode == "max" else val
            tier = STATUS_RANK.get(r.get("status", ""), 9)
            ev = r.get("event_utc", "unknown")
            ev_ord = (1, "") if ev == "unknown" else (0, ev)
            return (obj, tier, ev_ord, r.get("entry_id", ""))

        ranked = sorted(cands, key=sort_key)
        slot1 = ranked[0] if ranked else None
        h1 = norm_holder(slot1) if slot1 else ""
        slot2 = None
        for r in ranked[1:]:
            if norm_holder(r) != h1:
                slot2 = r
                break
        result[pkey] = (slot1, slot2)
    return result


def run_self_test() -> int:
    sample = [
        {"entry_id": "E001", "parameter_key": "M(7;5)", "value": "78", "record_state": "SUPERSEDED", "status": "VERIFIED", "original_authors": "Smith & Montemanni (2012)", "submitter": "import", "event_utc": "2026-12-29"},
        {"entry_id": "E002", "parameter_key": "M(7;5)", "value": "80", "record_state": "SUPERSEDED", "status": "VERIFIED", "original_authors": "Josh Means", "submitter": "Josh Means", "event_utc": "2027-01-05"},
        {"entry_id": "E003", "parameter_key": "M(7;5)", "value": "82", "record_state": "SUPERSEDED", "status": "VERIFIED", "original_authors": "Josh Means", "submitter": "Josh Means", "event_utc": "2027-01-06"},
        {"entry_id": "E004", "parameter_key": "M(7;5)", "value": "85", "record_state": "ACTIVE", "status": "VERIFIED", "original_authors": "Josh Means", "submitter": "Josh Means", "event_utc": "2027-01-07"},
        {"entry_id": "E005", "parameter_key": "M(7;5)", "value": "90", "record_state": "RETRACTED", "status": "RETRACTED", "original_authors": "Bad Bot", "submitter": "Bad Bot", "event_utc": "2027-01-08"},
    ]
    s1, s2 = compute_top2(sample, mode="max")["M(7;5)"]
    assert s1 is not None and s1["entry_id"] == "E004" and s1["value"] == "85"
    assert s2 is not None and s2["entry_id"] == "E001" and s2["value"] == "78"

    # Third-party beat shifts runner-up cleanly
    sample.append({"entry_id": "E006", "parameter_key": "M(7;5)", "value": "88", "record_state": "ACTIVE", "status": "VERIFIED", "original_authors": "Dr. Alice", "submitter": "Dr. Alice", "event_utc": "2027-01-10"})
    sample[3]["record_state"] = "SUPERSEDED"
    s1b, s2b = compute_top2(sample, mode="max")["M(7;5)"]
    assert s1b is not None and s1b["entry_id"] == "E006" and s1b["value"] == "88"
    assert s2b is not None and s2b["entry_id"] == "E004" and s2b["value"] == "85"

    # Exact numeric tie: VERIFIED > STAGED > CITED
    tie_sample = [
        {"entry_id": "T1", "parameter_key": "M(10;7)", "value": "1504", "record_state": "ACTIVE", "status": "CITED", "original_authors": "Bereg et al. (2017)", "submitter": "import", "event_utc": "unknown"},
        {"entry_id": "T2", "parameter_key": "M(10;7)", "value": "1504", "record_state": "ACTIVE", "status": "STAGED", "original_authors": "Independent Rebuilder", "submitter": "Independent Rebuilder", "event_utc": "2026-12-30"},
    ]
    t1, t2 = compute_top2(tie_sample, mode="max")["M(10;7)"]
    assert t1 is not None and t1["entry_id"] == "T2" and t2 is not None and t2["entry_id"] == "T1"

    # Single holder -> Slot #2 is None
    single = [
        {"entry_id": "S1", "parameter_key": "M(4;4)", "value": "4", "record_state": "ACTIVE", "status": "STAGED", "original_authors": "Blake, Cohen, and Deza (1979)", "submitter": "Josh Means", "event_utc": "2026-12-30"},
    ]
    u1, u2 = compute_top2(single, mode="max")["M(4;4)"]
    assert u1 is not None and u1["value"] == "4" and u2 is None

    print("ALL 4/4 TOP-2 DISTINCT-HOLDER SELF-TESTS PASSED.")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Compute Top-2 distinct-holder view from table/history.csv.")
    ap.add_argument("--history", type=Path, help="Path to table/history.csv")
    ap.add_argument("--mode", choices=["max", "min"], default="max")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if not args.history:
        ap.error("provide --history <path> or --self-test")

    with args.history.open(newline="", encoding="ascii") as fh:
        rows = list(csv.DictReader(fh))
    top2 = compute_top2(rows, mode=args.mode)
    n_two = sum(1 for _, s2 in top2.values() if s2 is not None)
    for pkey, (s1, s2) in top2.items():
        v1 = f"{s1['value']} ({s1['original_authors']}, {s1['status']})" if s1 else "-"
        v2 = f"{s2['value']} ({s2['original_authors']}, {s2['status']})" if s2 else "- (single holder so far)"
        print(f"{pkey:10s} | #1: {v1} | #2 (other holder): {v2}")
    print(f"SUMMARY: {len(top2)} parameter keys, {n_two} with a second distinct holder.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
