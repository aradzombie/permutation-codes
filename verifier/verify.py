#!/usr/bin/env python3
"""Exact zero-dependency verifier for Permutation Codes M(n, d).

Runs under `python -I -B` (isolated mode, Python 3.12+ standard library only,
zero network access, passive data only).

Checks:
  1. Single witness file (--file <path> -n <n> -d <d> -m <M>):
     7-bit ASCII, LF line endings only, no UTF-8 BOM, no local paths,
     exact permutation validation, zero duplicates, exact pairwise Hamming distance >= d.
  2. Full table (--table-root <dir>):
     - table/m_table.csv schema (18 STANDARD columns + 4 staging columns), ASCII/LF hygiene,
       non-empty lb_source/ub_source, ai_tools_used enum, Singleton bound,
       lb <= ub, optimality consistency, monotonicity across (n, d),
       no self-review (reviewer != submitter) on VERIFIED rows,
       exact SHA-256 and mathematical check of every VERIFIED and STAGED witness.
     - table/history.csv schema, ASCII/LF hygiene, entry_id uniqueness, supersedes links,
       exact SHA-256 and row-count checks for STAGED/VERIFIED history rows,
       STAGED history value == table staged_m, table lb == max(ACTIVE history value),
       and exact 1-to-1 coverage of ACTIVE history parameter keys vs table/m_table.csv.
  3. Append-only ledger check (--check-append-only <base_history.csv> --table-root <dir>):
     Ensures no existing history.csv row was deleted or had immutable fields mutated.

Exit codes:
  0  PASS
  1  FAIL
  2  USAGE / IO error
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import pathlib
import re
import sys
from operator import ne

REQUIRED_TABLE_COLUMNS = (
    "n",
    "d",
    "lb",
    "ub",
    "optimality",
    "status",
    "witness_file",
    "sha256",
    "lb_source",
    "ub_source",
    "original_authors",
    "digitized_by",
    "submitter",
    "ai_tools_used",
    "verifier_revision",
    "reviewer",
    "verified_utc",
    "notes",
    "staged_m",
    "staged_witness",
    "staged_sha256",
    "staged_check",
)

REQUIRED_HISTORY_COLUMNS = (
    "entry_id",
    "parameter_key",
    "value",
    "record_state",
    "supersedes_entry_id",
    "status",
    "witness_file",
    "sha256",
    "original_authors",
    "digitized_by",
    "submitter",
    "ai_tools_used",
    "verifier_revision",
    "reviewer",
    "event_utc",
    "event_reason",
)

IMMUTABLE_HISTORY_FIELDS = (
    "parameter_key",
    "value",
    "supersedes_entry_id",
    "witness_file",
    "sha256",
    "original_authors",
    "digitized_by",
    "submitter",
    "ai_tools_used",
    "event_utc",
    "event_reason",
)

ALLOWED_STATE_TRANSITIONS = {
    ("ACTIVE", "ACTIVE"),
    ("ACTIVE", "SUPERSEDED"),
    ("ACTIVE", "RETRACTED"),
    ("SUPERSEDED", "SUPERSEDED"),
    ("SUPERSEDED", "RETRACTED"),
    ("RETRACTED", "RETRACTED"),
}

ALLOWED_STATUS = {"VERIFIED", "STAGED", "CITED", "OPEN", "RETRACTED"}
ALLOWED_OPTIMALITY = {"PROVED_OPTIMAL", "OPEN"}
ALLOWED_AI_VALUES = {"yes", "no", "unknown"}
ALLOWED_RECORD_STATES = {"ACTIVE", "SUPERSEDED", "RETRACTED"}

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PA_FILENAME_RE = re.compile(r"^PA_(\d+)_(\d+)_(\d+)\.txt$")
LOCAL_PATH_PATTERNS = (
    re.compile(r"(?i)[a-z]:\\users\\"),
    re.compile(r"(?i)[a-z]:/users/"),
    re.compile(r"(?i)/users/[a-z0-9._-]+/"),
    re.compile(r"(?i)/home/[a-z0-9._-]+/"),
)
PLACEHOLDER_RE = re.compile(r"<[A-Z0-9_]+>")


def check_file_hygiene(path: pathlib.Path) -> tuple[list[str], bytes]:
    errors: list[str] = []
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append(f"{path.name}: contains UTF-8 BOM")
    if b"\r" in raw:
        errors.append(f"{path.name}: contains CR/CRLF line endings (use LF only)")
    if any(b > 127 for b in raw):
        errors.append(f"{path.name}: contains non-ASCII bytes")
        text = raw.decode("utf-8", errors="replace")
    else:
        text = raw.decode("ascii")
    for pat in LOCAL_PATH_PATTERNS:
        if pat.search(text):
            errors.append(f"{path.name}: contains local filesystem path")
            break
    return errors, raw


def verify_codebook_file(
    path: pathlib.Path,
    expected_n: int | None = None,
    expected_d: int | None = None,
    expected_m: int | None = None,
) -> tuple[bool, str, dict]:
    if not path.is_file():
        return False, f"MISSING_FILE {path}", {}

    hygiene_errs, raw = check_file_hygiene(path)
    if hygiene_errs:
        return False, "; ".join(hygiene_errs), {}

    text = raw.decode("ascii")
    perms: list[tuple[int, tuple[int, ...]]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        try:
            row = tuple(int(x) for x in parts)
        except ValueError:
            return False, f"NON_INTEGER_LINE_{lineno}", {}
        perms.append((lineno, row))

    if not perms:
        return False, "EMPTY_CODEBOOK", {}

    n = len(perms[0][1]) if expected_n is None else expected_n
    if n < 1:
        return False, "INVALID_N", {}
    m = len(perms)
    if expected_m is not None and m != expected_m:
        return False, f"COUNT_MISMATCH got={m} expected={expected_m}", {}

    target = set(range(n))
    rows: list[tuple[int, ...]] = []
    for lineno, row in perms:
        if len(row) != n:
            return False, f"ROW_LENGTH_MISMATCH line={lineno} got={len(row)} expected={n}", {}
        if set(row) != target:
            return False, f"NOT_A_PERMUTATION line={lineno}", {}
        rows.append(row)

    if len(set(rows)) != m:
        return False, "DUPLICATE_PERMUTATION", {}

    # Exact pairwise Hamming distance check using fast C-level map(ne, ...)
    min_hd = n + 1
    min_pair = None
    _sum = sum
    _map = map
    _ne = ne
    for i in range(m):
        ri = rows[i]
        for j in range(i + 1, m):
            hd = _sum(_map(_ne, ri, rows[j]))
            if hd < min_hd:
                min_hd = hd
                min_pair = (i, j)
                if expected_d is not None and hd < expected_d:
                    return (
                        False,
                        f"DISTANCE_VIOLATION pair=({i},{j}) hd={hd} < d={expected_d}",
                        {"n": n, "m": m, "min_hd": hd, "pair": (i, j)},
                    )

    if m == 1:
        min_hd = n

    if expected_d is not None and min_hd < expected_d:
        return (
            False,
            f"DISTANCE_TOO_SMALL min_hd={min_hd} < d={expected_d}",
            {"n": n, "m": m, "min_hd": min_hd},
        )

    sha = hashlib.sha256(raw).hexdigest()
    return True, "PASS", {"n": n, "m": m, "min_hd": min_hd, "min_pair": min_pair, "sha256": sha}


def _check_safe_relpath(rel: str, required_prefix: str) -> str | None:
    if "\\" in rel or rel.startswith("/") or ".." in pathlib.PurePosixPath(rel).parts:
        return f"unsafe path '{rel}'"
    if not rel.startswith(required_prefix):
        return f"path '{rel}' must start with '{required_prefix}'"
    return None


def _count_witness_rows(path: pathlib.Path) -> int:
    text = path.read_bytes().decode("ascii")
    return sum(1 for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#"))


def verify_history(
    root: pathlib.Path,
    table_meta: dict[str, dict],
    verified_witnesses: dict[str, tuple[str, int]],
) -> list[str]:
    errors: list[str] = []
    hist_path = root / "table" / "history.csv"
    if not hist_path.is_file():
        return [f"Missing required ledger {hist_path}"]

    hygiene_errs, _ = check_file_hygiene(hist_path)
    errors.extend(hygiene_errs)
    if hygiene_errs:
        return errors

    with hist_path.open("r", encoding="ascii", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return ["table/history.csv: empty file or missing header"]
        missing_cols = [c for c in REQUIRED_HISTORY_COLUMNS if c not in reader.fieldnames]
        if missing_cols:
            return [f"table/history.csv: missing required columns {missing_cols}"]
        rows = list(reader)

    seen_ids: set[str] = set()
    active_pkeys: set[str] = set()
    active_vals: dict[str, list[int]] = {}
    for idx, r in enumerate(rows, 2):
        eid = r["entry_id"].strip()
        if not eid:
            errors.append(f"history.csv row {idx}: empty entry_id")
            continue
        if eid in seen_ids:
            errors.append(f"history.csv row {idx}: duplicate entry_id '{eid}'")
        seen_ids.add(eid)

        pkey = r["parameter_key"].strip()
        m_key = re.match(r"^M\((\d+);(\d+)\)$", pkey)
        if not m_key:
            errors.append(f"history.csv row {idx}: invalid parameter_key '{pkey}' (expected M(n;d))")

        val: int | None = None
        try:
            val = int(r["value"])
            if val < 1:
                errors.append(f"history.csv row {idx}: value must be >= 1")
        except ValueError:
            errors.append(f"history.csv row {idx}: bad integer value '{r['value']}'")

        rstate = r["record_state"].strip()
        if rstate not in ALLOWED_RECORD_STATES:
            errors.append(f"history.csv row {idx}: invalid record_state '{rstate}'")
        if rstate == "ACTIVE":
            active_pkeys.add(pkey)
            if val is not None:
                active_vals.setdefault(pkey, []).append(val)
            if pkey not in table_meta:
                errors.append(
                    f"history.csv row {idx}: ACTIVE parameter_key '{pkey}' does not exist in table/m_table.csv"
                )

        status = r["status"].strip()
        if status not in ALLOWED_STATUS:
            errors.append(f"history.csv row {idx}: invalid status '{status}'")

        ai_used = r["ai_tools_used"].strip()
        if ai_used not in ALLOWED_AI_VALUES:
            errors.append(f"history.csv row {idx}: invalid ai_tools_used '{ai_used}'")

        if (rstate == "RETRACTED" or status == "RETRACTED") and not r["event_reason"].strip():
            errors.append(f"history.csv row {idx}: RETRACTED entry must have a non-empty event_reason")

        ev_utc = r["event_utc"].strip()
        if ev_utc != "unknown" and not DATE_RE.match(ev_utc):
            errors.append(f"history.csv row {idx}: event_utc '{ev_utc}' must be YYYY-MM-DD or 'unknown'")

        orig = r["original_authors"].strip()
        sub = r["submitter"].strip()
        rev = r["reviewer"].strip()
        if not orig or not sub:
            errors.append(f"history.csv row {idx}: original_authors and submitter must be non-empty")

        wf = r["witness_file"].strip()
        sha = r["sha256"].strip()
        if status == "VERIFIED":
            if not wf or not SHA256_RE.match(sha):
                errors.append(f"history.csv row {idx}: VERIFIED entry missing witness_file or valid sha256")
            else:
                path_err = _check_safe_relpath(wf, "table/witnesses/")
                if path_err:
                    errors.append(f"history.csv row {idx}: {path_err}")
                elif wf in verified_witnesses:
                    vsha, vm = verified_witnesses[wf]
                    if vsha != sha:
                        errors.append(f"history.csv row {idx}: sha256 mismatch for {wf}")
                    if val is not None and vm != val:
                        errors.append(
                            f"history.csv row {idx}: VERIFIED value={val} != witness size={vm} for {wf}"
                        )
                else:
                    fp = root / wf
                    if not fp.is_file():
                        errors.append(f"history.csv row {idx}: missing witness_file {wf}")
                    else:
                        h_errs, raw = check_file_hygiene(fp)
                        if h_errs:
                            errors.append(f"history.csv row {idx}: {'; '.join(h_errs)}")
                        elif hashlib.sha256(raw).hexdigest() != sha:
                            errors.append(f"history.csv row {idx}: sha256 mismatch on disk for {wf}")
                        elif val is not None and _count_witness_rows(fp) != val:
                            errors.append(
                                f"history.csv row {idx}: VERIFIED value={val} != witness row count for {wf}"
                            )
            if not rev or not r["verifier_revision"].strip():
                errors.append(f"history.csv row {idx}: VERIFIED entry missing reviewer or verifier_revision")
            elif rev.lower() == sub.lower():
                errors.append(f"history.csv row {idx}: self-review forbidden (reviewer == submitter '{rev}')")
            if rstate == "ACTIVE" and pkey in table_meta:
                tm = table_meta[pkey]
                if tm["status"] != "VERIFIED":
                    errors.append(
                        f"history.csv row {idx}: ACTIVE VERIFIED row for {pkey} conflicts with table status '{tm['status']}'"
                    )
                elif val is not None and val != tm["lb"]:
                    errors.append(
                        f"history.csv row {idx}: ACTIVE VERIFIED value={val} != table lb={tm['lb']} for {pkey}"
                    )
                if wf and tm["witness_file"] and wf != tm["witness_file"]:
                    errors.append(
                        f"history.csv row {idx}: ACTIVE VERIFIED witness_file '{wf}' != table witness_file '{tm['witness_file']}'"
                    )
                if ai_used != tm["ai_tools_used"]:
                    errors.append(
                        f"history.csv row {idx}: ACTIVE VERIFIED ai_tools_used='{ai_used}' != table ai_tools_used='{tm['ai_tools_used']}' for {pkey}"
                    )
        elif status == "STAGED":
            if not wf or not SHA256_RE.match(sha):
                errors.append(f"history.csv row {idx}: STAGED entry missing witness_file or valid sha256")
            else:
                path_err = _check_safe_relpath(wf, "submissions/")
                if path_err:
                    errors.append(f"history.csv row {idx}: {path_err}")
                elif wf in verified_witnesses:
                    vsha, vm = verified_witnesses[wf]
                    if vsha != sha:
                        errors.append(f"history.csv row {idx}: sha256 mismatch for {wf}")
                    if val is not None and vm != val:
                        errors.append(
                            f"history.csv row {idx}: STAGED value={val} != witness size={vm} for {wf}"
                        )
                else:
                    fp = root / wf
                    if not fp.is_file():
                        errors.append(f"history.csv row {idx}: missing staged witness_file {wf}")
                    else:
                        h_errs, raw = check_file_hygiene(fp)
                        if h_errs:
                            errors.append(f"history.csv row {idx}: {'; '.join(h_errs)}")
                        elif hashlib.sha256(raw).hexdigest() != sha:
                            errors.append(f"history.csv row {idx}: sha256 mismatch on disk for {wf}")
                        elif val is not None and _count_witness_rows(fp) != val:
                            errors.append(
                                f"history.csv row {idx}: STAGED value={val} != witness row count for {wf}"
                            )
            if rev or r["verifier_revision"].strip():
                errors.append(f"history.csv row {idx}: STAGED entry must have empty reviewer and verifier_revision")
            if rstate == "ACTIVE" and pkey in table_meta:
                tm = table_meta[pkey]
                if tm["status"] != "STAGED":
                    errors.append(
                        f"history.csv row {idx}: ACTIVE STAGED row for {pkey} conflicts with table status '{tm['status']}'"
                    )
                else:
                    if val is not None and tm["staged_m"] is not None and val != tm["staged_m"]:
                        errors.append(
                            f"history.csv row {idx}: STAGED history value={val} != table staged_m={tm['staged_m']} for {pkey}"
                        )
                    if wf != tm["staged_witness"] or sha != tm["staged_sha256"]:
                        errors.append(
                            f"history.csv row {idx}: STAGED history witness/sha256 does not match table staged_witness for {pkey}"
                        )
                    if ai_used != tm["ai_tools_used"]:
                        errors.append(
                            f"history.csv row {idx}: STAGED history ai_tools_used='{ai_used}' != table ai_tools_used='{tm['ai_tools_used']}' for {pkey}"
                        )

    # Validate supersedes links and state-transition referential integrity after full scan
    rows_by_id: dict[str, dict[str, str]] = {r["entry_id"].strip(): r for r in rows if r["entry_id"].strip()}
    referenced_by: dict[str, list[dict[str, str]]] = {}
    for idx, r in enumerate(rows, 2):
        sup = r["supersedes_entry_id"].strip()
        if sup:
            if sup not in seen_ids:
                errors.append(f"history.csv row {idx}: supersedes_entry_id '{sup}' does not exist")
            else:
                referenced_by.setdefault(sup, []).append(r)

    for idx, r in enumerate(rows, 2):
        eid = r["entry_id"].strip()
        if not eid:
            continue
        rstate = r["record_state"].strip()
        status = r["status"].strip()
        sup = r["supersedes_entry_id"].strip()
        if rstate == "SUPERSEDED" and eid not in referenced_by:
            errors.append(
                f"history.csv row {idx}: SUPERSEDED entry '{eid}' is not referenced by any superseding row's supersedes_entry_id"
            )
        if sup and sup in rows_by_id and rstate != "RETRACTED" and status != "RETRACTED":
            old_row = rows_by_id[sup]
            old_rstate = old_row["record_state"].strip()
            old_status = old_row["status"].strip()
            if old_row["parameter_key"].strip() == r["parameter_key"].strip():
                try:
                    new_v = int(r["value"])
                    old_v = int(old_row["value"])
                except ValueError:
                    new_v = old_v = None
                if new_v is not None and old_v is not None:
                    if old_rstate != "RETRACTED" and old_status != "RETRACTED" and new_v < old_v:
                        errors.append(
                            f"history.csv row {idx}: superseding entry '{eid}' lowers value ({new_v} < {old_v}) "
                            f"of non-retracted entry '{sup}'; lowering a bound requires retracting '{sup}' first with an explicit retraction reason"
                        )
                    elif (old_rstate == "RETRACTED" or old_status == "RETRACTED") and new_v < old_v and not r["event_reason"].strip():
                        errors.append(
                            f"history.csv row {idx}: entry '{eid}' lowering value after retraction of '{sup}' requires a non-empty event_reason"
                        )
        if rstate == "RETRACTED" or status == "RETRACTED":
            has_audit_ref = any(ref["event_reason"].strip() for ref in referenced_by.get(eid, []))
            is_audit_event = (
                bool(sup)
                and sup in rows_by_id
                and (
                    rows_by_id[sup]["record_state"].strip() == "RETRACTED"
                    or rows_by_id[sup]["status"].strip() == "RETRACTED"
                )
                and bool(r["event_reason"].strip())
            )
            if not has_audit_ref and not is_audit_event:
                errors.append(
                    f"history.csv row {idx}: RETRACTED entry '{eid}' must be referenced by an appended retraction or restoration row via supersedes_entry_id with a non-empty event_reason"
                )

    expected_pkeys = set(table_meta.keys())
    missing_pkeys = sorted(expected_pkeys - active_pkeys)
    if missing_pkeys:
        errors.append(f"history.csv: missing ACTIVE entries for table parameter_keys {missing_pkeys}")

    # Verify table lb == highest ACTIVE history value for every parameter key
    for pkey, tm in sorted(table_meta.items()):
        if pkey in active_vals and active_vals[pkey]:
            max_active = max(active_vals[pkey])
            if max_active != tm["lb"]:
                errors.append(
                    f"history.csv: highest ACTIVE value={max_active} != table lb={tm['lb']} for {pkey}"
                )

    return errors


def verify_history_append_only(old_hist_path: pathlib.Path, new_hist_path: pathlib.Path) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not old_hist_path.is_file():
        return False, [f"Missing base history file: {old_hist_path}"]
    if not new_hist_path.is_file():
        return False, [f"Missing current history file: {new_hist_path}"]

    with old_hist_path.open("r", encoding="ascii", newline="") as f:
        old_rows = {r["entry_id"].strip(): r for r in csv.DictReader(f)}
    with new_hist_path.open("r", encoding="ascii", newline="") as f:
        new_rows = {r["entry_id"].strip(): r for r in csv.DictReader(f)}

    added_by_sup: dict[str, list[dict[str, str]]] = {}
    for eid, new_r in new_rows.items():
        if eid not in old_rows:
            sup = new_r.get("supersedes_entry_id", "").strip()
            if sup:
                added_by_sup.setdefault(sup, []).append(new_r)

    for eid, old_r in sorted(old_rows.items()):
        if eid not in new_rows:
            errors.append(f"append-only violation: entry_id '{eid}' was deleted from table/history.csv")
            continue
        new_r = new_rows[eid]
        for field in IMMUTABLE_HISTORY_FIELDS:
            if old_r.get(field, "") != new_r.get(field, ""):
                errors.append(
                    f"append-only violation: entry_id '{eid}' mutated immutable field '{field}' "
                    f"('{old_r.get(field, '')}' -> '{new_r.get(field, '')}')"
                )
        old_state = old_r.get("record_state", "").strip()
        new_state = new_r.get("record_state", "").strip()
        if (old_state, new_state) not in ALLOWED_STATE_TRANSITIONS:
            errors.append(
                f"append-only violation: entry_id '{eid}' illegal record_state transition "
                f"'{old_state}' -> '{new_state}'"
            )
        old_st = old_r.get("status", "").strip()
        new_st = new_r.get("status", "").strip()
        if old_st != new_st and not (new_st == "RETRACTED" and new_state == "RETRACTED"):
            errors.append(
                f"append-only violation: entry_id '{eid}' illegal status change '{old_st}' -> '{new_st}'"
            )
        if old_state == "ACTIVE" and new_state == "SUPERSEDED":
            if eid not in added_by_sup:
                errors.append(
                    f"append-only violation: entry_id '{eid}' transitioned ACTIVE -> SUPERSEDED without a newly appended row referencing supersedes_entry_id='{eid}'"
                )
        if old_state in ("ACTIVE", "SUPERSEDED") and new_state == "RETRACTED":
            if not any(ar.get("event_reason", "").strip() for ar in added_by_sup.get(eid, [])):
                errors.append(
                    f"append-only violation: entry_id '{eid}' transitioned {old_state} -> RETRACTED without a newly appended row referencing supersedes_entry_id='{eid}' with a non-empty event_reason"
                )

    return len(errors) == 0, errors


def verify_table(root: pathlib.Path) -> tuple[bool, list[str], dict]:
    csv_path = root / "table" / "m_table.csv"
    if not csv_path.is_file():
        return False, [f"Missing {csv_path}"], {}

    hygiene_errs, _ = check_file_hygiene(csv_path)
    if hygiene_errs:
        return False, hygiene_errs, {}

    errors: list[str] = []
    rows_by_nd: dict[tuple[int, int], tuple[int, int | None, str]] = {}
    table_meta: dict[str, dict] = {}
    verified_witnesses: dict[str, tuple[str, int]] = {}
    counts = {
        "rows": 0,
        "VERIFIED": 0,
        "STAGED": 0,
        "CITED": 0,
        "OPEN": 0,
        "RETRACTED": 0,
        "witnesses_checked": 0,
        "unindexed_witnesses_checked": 0,
    }

    with csv_path.open("r", encoding="ascii", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return False, ["table/m_table.csv: empty file or missing header"], counts
        missing_cols = [c for c in REQUIRED_TABLE_COLUMNS if c not in reader.fieldnames]
        if missing_cols:
            return False, [f"table/m_table.csv: missing required columns {missing_cols}"], counts

        for idx, r in enumerate(reader, 2):
            counts["rows"] += 1
            for col, val in r.items():
                if val and PLACEHOLDER_RE.search(val):
                    errors.append(f"Row {idx} col {col}: unresolved placeholder '{val}'")

            try:
                n = int(r["n"])
                d = int(r["d"])
                lb = int(r["lb"])
                ub = int(r["ub"]) if r["ub"].strip() else None
            except ValueError as e:
                errors.append(f"Row {idx}: bad integer ({e})")
                continue

            if not (1 <= d <= n):
                errors.append(f"Row {idx}: invalid (n={n}, d={d})")
            if lb < 1:
                errors.append(f"Row {idx}: lb must be >= 1")
            singleton = math.factorial(n) // math.factorial(d - 1)
            if lb > singleton:
                errors.append(f"Row {idx}: lb={lb} exceeds Singleton bound {singleton}")
            if ub is not None:
                if lb > ub:
                    errors.append(f"Row {idx}: lb={lb} > ub={ub}")
                if ub > singleton:
                    errors.append(f"Row {idx}: ub={ub} exceeds Singleton bound {singleton}")
            if (n, d) in rows_by_nd:
                errors.append(f"Row {idx}: duplicate entry for (n={n}, d={d})")

            opt = r["optimality"].strip()
            if opt not in ALLOWED_OPTIMALITY:
                errors.append(f"Row {idx}: invalid optimality '{opt}'")
            elif opt == "PROVED_OPTIMAL" and (ub is None or lb != ub):
                errors.append(f"Row {idx}: PROVED_OPTIMAL requires lb == ub (got lb={lb}, ub={ub})")

            lb_src = r["lb_source"].strip()
            ub_src = r["ub_source"].strip()
            if not lb_src:
                errors.append(f"Row {idx}: empty lb_source")
            if not ub_src:
                errors.append(f"Row {idx}: empty ub_source")

            orig = r["original_authors"].strip()
            dig = r["digitized_by"].strip()
            sub = r["submitter"].strip()
            if not orig or not dig or not sub:
                errors.append(f"Row {idx}: original_authors, digitized_by, and submitter must be non-empty")

            ai_used = r["ai_tools_used"].strip()
            if ai_used not in ALLOWED_AI_VALUES:
                errors.append(f"Row {idx}: invalid ai_tools_used '{ai_used}' (must be yes, no, or unknown)")

            status = r["status"].strip()
            if status not in ALLOWED_STATUS:
                errors.append(f"Row {idx}: unknown status '{status}'")
                continue
            counts[status] += 1
            rows_by_nd[(n, d)] = (lb, ub, status)

            wf = r["witness_file"].strip()
            sha = r["sha256"].strip()
            vrev = r["verifier_revision"].strip()
            rev = r["reviewer"].strip()
            vutc = r["verified_utc"].strip()
            sm_raw = r["staged_m"].strip()
            swf = r["staged_witness"].strip()
            ssha = r["staged_sha256"].strip()
            schk = r["staged_check"].strip()

            sm_int: int | None = None
            if status == "VERIFIED":
                if not wf or not SHA256_RE.match(sha):
                    errors.append(f"Row {idx}: VERIFIED row missing witness_file or valid 64-hex sha256")
                else:
                    path_err = _check_safe_relpath(wf, "table/witnesses/")
                    if path_err:
                        errors.append(f"Row {idx}: {path_err}")
                    else:
                        ok, msg, info = verify_codebook_file(root / wf, expected_n=n, expected_d=d, expected_m=lb)
                        if not ok:
                            errors.append(f"Row {idx} ({wf}): {msg}")
                        elif info["sha256"] != sha:
                            errors.append(f"Row {idx} ({wf}): sha256 mismatch got={info['sha256']} expected={sha}")
                        else:
                            verified_witnesses[wf] = (sha, info["m"])
                            counts["witnesses_checked"] += 1
                if not vrev or not rev or not DATE_RE.match(vutc):
                    errors.append(f"Row {idx}: VERIFIED row missing verifier_revision, reviewer, or YYYY-MM-DD verified_utc")
                elif rev.lower() == sub.lower():
                    errors.append(f"Row {idx}: self-review forbidden (reviewer == submitter '{rev}')")
            elif status == "STAGED":
                if any((wf, sha, vrev, rev, vutc)):
                    errors.append(
                        f"Row {idx}: STAGED row must leave witness_file, sha256, verifier_revision, reviewer, verified_utc empty"
                    )
                try:
                    sm_int = int(sm_raw)
                except ValueError:
                    errors.append(f"Row {idx}: STAGED row has invalid staged_m '{sm_raw}'")
                    sm_int = None
                if sm_int is not None and not (1 <= sm_int <= lb):
                    errors.append(f"Row {idx}: staged_m={sm_int} must satisfy 1 <= staged_m <= lb={lb}")
                if not swf or not SHA256_RE.match(ssha) or not schk:
                    errors.append(f"Row {idx}: STAGED row missing staged_witness, valid 64-hex staged_sha256, or staged_check")
                else:
                    path_err = _check_safe_relpath(swf, "submissions/")
                    if path_err:
                        errors.append(f"Row {idx}: {path_err}")
                    elif sm_int is not None:
                        ok, msg, info = verify_codebook_file(root / swf, expected_n=n, expected_d=d, expected_m=sm_int)
                        if not ok:
                            errors.append(f"Row {idx} ({swf}): {msg}")
                        elif info["sha256"] != ssha:
                            errors.append(f"Row {idx} ({swf}): staged_sha256 mismatch got={info['sha256']} expected={ssha}")
                        else:
                            verified_witnesses[swf] = (ssha, info["m"])
                            counts["witnesses_checked"] += 1
            elif status in ("CITED", "OPEN"):
                if any((wf, sha, vrev, rev, vutc, sm_raw, swf, ssha, schk)):
                    errors.append(f"Row {idx}: {status} row must leave witness and staging fields empty")

            table_meta[f"M({n};{d})"] = {
                "n": n,
                "d": d,
                "lb": lb,
                "ub": ub,
                "status": status,
                "ai_tools_used": ai_used,
                "witness_file": wf,
                "sha256": sha,
                "staged_m": sm_int,
                "staged_witness": swf,
                "staged_sha256": ssha,
            }

    # Monotonicity checks across present entries
    for (n, d), (lb, _, _) in rows_by_nd.items():
        if (n, d + 1) in rows_by_nd and lb < rows_by_nd[(n, d + 1)][0]:
            errors.append(f"Monotonicity violation: M({n},{d})={lb} < M({n},{d+1})={rows_by_nd[(n, d+1)][0]}")
        if (n - 1, d) in rows_by_nd and lb < rows_by_nd[(n - 1, d)][0]:
            errors.append(f"Monotonicity violation: M({n},{d})={lb} < M({n-1},{d})={rows_by_nd[(n-1, d)][0]}")

    errors.extend(verify_history(root, table_meta, verified_witnesses))

    # Also verify EVERY unindexed witness file under submissions/ (for outside PRs that do not touch m_table.csv yet)
    subs_root = root / "submissions"
    if subs_root.is_dir():
        for fp in sorted(subs_root.rglob("*")):
            if not fp.is_file():
                continue
            rel = fp.relative_to(root).as_posix()
            if fp.name == "HOW.md" and fp.parent.parent == subs_root:
                continue
            if fp.name.upper() == "HOW.MD":
                errors.append(
                    f"Unindexed submission file '{rel}': nested HOW.md is forbidden (only submissions/<slug>/HOW.md is permitted)"
                )
                continue
            if fp.name == "README.md" and fp.parent == subs_root:
                continue
            if fp.parent == subs_root:
                errors.append(
                    f"Unindexed submission file '{rel}': loose files directly under submissions/ are forbidden "
                    "(place files inside submissions/<YYYY-MM-DD>-<slug>/)"
                )
                continue
            if rel in verified_witnesses:
                continue
            m_fn = PA_FILENAME_RE.match(fp.name)
            if not m_fn:
                errors.append(
                    f"Unindexed submission file '{rel}': filename must match PA_<M>_<n>_<d>.txt"
                )
                continue
            exp_m, exp_n, exp_d = int(m_fn.group(1)), int(m_fn.group(2)), int(m_fn.group(3))
            if not (1 <= exp_d <= exp_n) or exp_m < 1:
                errors.append(
                    f"Unindexed submission witness '{rel}': invalid parameters M={exp_m}, n={exp_n}, d={exp_d}"
                )
                continue
            singleton = math.factorial(exp_n) // math.factorial(exp_d - 1)
            if exp_m > singleton:
                errors.append(
                    f"Unindexed submission witness '{rel}': M={exp_m} exceeds Singleton bound {singleton}"
                )
                continue
            ok, msg, _ = verify_codebook_file(fp, expected_n=exp_n, expected_d=exp_d, expected_m=exp_m)
            if not ok:
                errors.append(f"Unindexed submission witness '{rel}': {msg}")
            else:
                counts["unindexed_witnesses_checked"] += 1

    return len(errors) == 0, errors, counts


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Exact verifier for Permutation Codes M(n, d)")
    ap.add_argument("--file", type=pathlib.Path, help="Verify a single permutation codebook file")
    ap.add_argument("-n", type=int, help="Expected permutation length n")
    ap.add_argument("-d", type=int, help="Expected minimum Hamming distance d")
    ap.add_argument("-m", type=int, help="Expected codebook size M")
    ap.add_argument("--table-root", type=pathlib.Path, help="Verify table/m_table.csv, table/history.csv, and all witnesses")
    ap.add_argument(
        "--check-append-only",
        type=pathlib.Path,
        help="Path to base table/history.csv to verify current table/history.csv is strictly append-only",
    )
    args = ap.parse_args(argv)

    if args.check_append_only is not None:
        if args.table_root is None:
            ap.error("--check-append-only requires --table-root")
        ok, errs = verify_history_append_only(args.check_append_only, args.table_root / "table" / "history.csv")
        if ok:
            print("PASS: table/history.csv is strictly append-only relative to base.")
            return 0
        for e in errs:
            print(f"FAIL: {e}")
        return 1

    if args.table_root is not None:
        ok, errs, counts = verify_table(args.table_root)
        if ok:
            print(
                f"PASS table verification: {counts['rows']} rows "
                f"(VERIFIED={counts['VERIFIED']}, STAGED={counts['STAGED']}, CITED={counts['CITED']}, OPEN={counts['OPEN']}), "
                f"{counts['witnesses_checked']} indexed witnesses + {counts['unindexed_witnesses_checked']} unindexed submission witnesses checked cleanly."
            )
            return 0
        for e in errs:
            print(f"FAIL: {e}")
        return 1

    if args.file is not None:
        ok, msg, info = verify_codebook_file(args.file, args.n, args.d, args.m)
        if ok:
            print(f"PASS {args.file.name}: M={info['m']} n={info['n']} min_hd={info['min_hd']} sha256={info['sha256'][:16]}...")
            return 0
        print(f"FAIL {args.file.name}: {msg}")
        return 1

    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
