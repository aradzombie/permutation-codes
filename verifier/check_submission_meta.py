#!/usr/bin/env python3
"""Shared zero-dependency metadata, AI-disclosure, and file-hygiene checker.

Runs under `python -I` (isolated mode, stdlib only, zero network, passive data only).
Enforces SUBMISSION_FORMAT.md, RULES.md, and AI_POLICY.md across all tables.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

REQUIRED_KEYS = (
    "Submitter",
    "Affiliation",
    "Date-UTC",
    "Table",
    "Submission-Kind",
    "Target-Parameters",
    "Original-Authors",
    "Digitized-By",
    "Source-Reference",
    "Prior-Work-Credit",
    "Reuse-Rights",
    "AI-Tools-Used",
    "AI-Disclosure",
    "Verifier-Command",
)

FORBIDDEN_KEYS = {
    "status",
    "reviewer",
    "verifier-revision",
    "verified-utc",
    "verified-by",
    "approved-by",
    "approved",
}

ALLOWED_TABLES = {
    "permutation-codes",
    "difference-triangle-sets",
    "difference-sets",
}

ALLOWED_KINDS = {
    "new-witness",
    "tie-witness",
    "imported-citation",
    "correction",
}

ALLOWED_AI_VALUES = {"yes", "no", "unknown"}

FORBIDDEN_EXTENSIONS = {
    ".py",
    ".sh",
    ".bat",
    ".cmd",
    ".ps1",
    ".exe",
    ".dll",
    ".so",
    ".dylib",
    ".ipynb",
    ".pkl",
    ".pickle",
    ".zip",
    ".tar",
    ".gz",
    ".7z",
    ".jar",
    ".js",
    ".rb",
    ".pl",
    ".c",
    ".cpp",
    ".h",
    ".rs",
}

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LOCAL_PATH_PATTERNS = (
    re.compile(r"(?i)[a-z]:\\users\\"),
    re.compile(r"(?i)[a-z]:/users/"),
    re.compile(r"(?i)/users/[a-z0-9._-]+/"),
    re.compile(r"(?i)/home/[a-z0-9._-]+/"),
)

NO_PLACEHOLDER_KEYS = (
    "Submitter",
    "Affiliation",
    "Target-Parameters",
    "Original-Authors",
    "Digitized-By",
    "Source-Reference",
    "Prior-Work-Credit",
    "Reuse-Rights",
    "AI-Disclosure",
    "Verifier-Command",
)
NONE_ALLOWED_KEYS = frozenset({"Digitized-By", "Prior-Work-Credit", "AI-Disclosure"})

# Shared placeholder set (case-insensitive, trimmed) for cross-repo parity.
SHARED_PLACEHOLDERS = frozenset({
    "",
    "tbd",
    "tba",
    "tbc",
    "to be determined",
    "to be announced",
    "todo",
    "fixme",
    "placeholder",
    "anonymous",
    "anon",
    "unknown",
    "none",
    "n/a",
    "na",
    "xxx",
    "-",
    "--",
    "---",
    "?",
    "??",
    "???",
    "fill in",
    "insert name",
    "your name",
    "example",
})

PLACEHOLDER_TOKEN_RE = re.compile(
    r"(?i)(?:^|\b)(?:tbd|tba|tbc|todo|placeholder|fixme|to be determined|to be announced|insert name|your name)(?:\b|$)|<[^>]+>|\?\?\?"
)
PRIOR_WORK_CUE_RE = re.compile(
    r"(?i)\b(?:based on|adapted from|derived from|modified from|extends|extending|from|table|paper|doi|arxiv|http|https)\b|(?:19|20)\d{2}"
)


def check_text_hygiene(path: Path) -> list[str]:
    errors: list[str] = []
    raw = path.read_bytes()
    if b"\r" in raw:
        errors.append(f"{path.name}: contains CR/CRLF line endings (use LF only)")
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append(f"{path.name}: contains UTF-8 BOM (disallowed)")
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        errors.append(f"{path.name}: contains non-ASCII bytes (use 7-bit ASCII)")
        text = raw.decode("utf-8", errors="replace")
    for pat in LOCAL_PATH_PATTERNS:
        if pat.search(text):
            errors.append(f"{path.name}: contains local filesystem path ({pat.pattern})")
            break
    return errors


def check_how_md(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"missing required file: {path.name}"]

    errors.extend(check_text_hygiene(path))
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()

    headers: dict[str, str] = {}
    seen_lower: set[str] = set()
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if line.strip() == "":
            break
        if ":" not in line:
            errors.append(f"{path.name}: line {idx + 1} in header block is not 'Key: value'")
            idx += 1
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        low = key.lower()
        if low in FORBIDDEN_KEYS:
            errors.append(f"{path.name}: forbidden self-verification header '{key}' (maintainers only)")
        if low in seen_lower:
            errors.append(f"{path.name}: duplicate header '{key}'")
        seen_lower.add(low)
        headers[key] = val
        idx += 1

    for req in REQUIRED_KEYS:
        if req not in headers or not headers[req]:
            errors.append(f"{path.name}: missing or empty required header '{req}'")

    for pkey in NO_PLACEHOLDER_KEYS:
        pval = headers.get(pkey, "").strip()
        if not pval:
            continue
        pnorm = " ".join(pval.split()).lower()
        disallowed = SHARED_PLACEHOLDERS - {"none"} if pkey in NONE_ALLOWED_KEYS else SHARED_PLACEHOLDERS
        if pnorm in disallowed or PLACEHOLDER_TOKEN_RE.search(pnorm):
            errors.append(
                f"{path.name}: header '{pkey}' contains placeholder text ('{pval}'); "
                "please replace it with factual details (see CREDITS.md for examples)"
            )

    sub_val = headers.get("Submitter", "").strip()
    if " ".join(sub_val.split()).lower() in SHARED_PLACEHOLDERS:
        errors.append(
            f"{path.name}: Submitter cannot be '{sub_val}'; please provide a public name or handle"
        )

    orig_val = headers.get("Original-Authors", "").strip()
    src_val = headers.get("Source-Reference", "").strip()
    prior_val = headers.get("Prior-Work-Credit", "").strip()
    builds_on_prior = (
        (bool(src_val) and (" ".join(src_val.split()).lower() != "original construction" or bool(PRIOR_WORK_CUE_RE.search(src_val))))
        or (bool(prior_val) and not prior_val.lower().startswith("none"))
    )
    if " ".join(orig_val.split()).lower() in SHARED_PLACEHOLDERS:
        if builds_on_prior:
            errors.append(
                f"{path.name}: Original-Authors cannot be '{orig_val}' when Source-Reference or "
                "Prior-Work-Credit names a prior paper or starting entry; please name the original "
                "authors so earlier researchers receive proper credit (see CREDITS.md)"
            )
        else:
            errors.append(
                f"{path.name}: Original-Authors cannot be '{orig_val}'; even for a from-scratch "
                "construction, please name the author(s) (see CREDITS.md)"
            )

    if "Date-UTC" in headers and not DATE_RE.match(headers["Date-UTC"]):
        errors.append(f"{path.name}: Date-UTC '{headers['Date-UTC']}' must match YYYY-MM-DD")

    if "Table" in headers and headers["Table"] not in ALLOWED_TABLES:
        errors.append(f"{path.name}: Table '{headers['Table']}' not in {sorted(ALLOWED_TABLES)}")

    if "Submission-Kind" in headers and headers["Submission-Kind"] not in ALLOWED_KINDS:
        errors.append(f"{path.name}: Submission-Kind '{headers['Submission-Kind']}' not in {sorted(ALLOWED_KINDS)}")

    ai_used = headers.get("AI-Tools-Used", "")
    ai_disc = headers.get("AI-Disclosure", "")
    if ai_used not in ALLOWED_AI_VALUES:
        errors.append(f"{path.name}: AI-Tools-Used '{ai_used}' must be one of {sorted(ALLOWED_AI_VALUES)}")
    else:
        if ai_used == "no" and ai_disc != "None":
            errors.append(f"{path.name}: AI-Tools-Used is 'no' so AI-Disclosure must be exactly 'None'")
        if ai_used == "yes" and (not ai_disc or ai_disc.lower() in {"none", "n/a", "tbd"}):
            errors.append(f"{path.name}: AI-Tools-Used is 'yes' so AI-Disclosure must describe tools and checks")
        if ai_used == "unknown" and headers.get("Submission-Kind") != "imported-citation":
            errors.append(
                f"{path.name}: AI-Tools-Used 'unknown' is only permitted for historical imported-citation records"
            )

    body = "\n".join(lines[idx + 1 :]).strip() if idx < len(lines) else ""
    if len(body) < 20:
        errors.append(f"{path.name}: missing reproduction/method notes after blank line")

    return errors


def check_submission_dir(sub_dir: Path) -> list[str]:
    errors: list[str] = []
    if not sub_dir.is_dir():
        return [f"not a directory: {sub_dir}"]

    how_path = sub_dir / "HOW.md"
    errors.extend(check_how_md(how_path))

    data_files = []
    for item in sorted(sub_dir.rglob("*")):
        if item.is_dir():
            continue
        if item.suffix.lower() in FORBIDDEN_EXTENSIONS:
            errors.append(f"{item.name}: forbidden executable/archive/code extension '{item.suffix}'")
            continue
        if item == how_path:
            continue
        if item.name.upper() == "HOW.MD":
            errors.append(
                f"{item.relative_to(sub_dir).as_posix()}: nested HOW.md is forbidden; "
                "place a single HOW.md directly inside the submission folder"
            )
            continue
        data_files.append(item)
        errors.extend(check_text_hygiene(item))

    if not data_files:
        if how_path.is_file():
            parsed_kind = ""
            for ln in how_path.read_text(encoding="utf-8", errors="replace").splitlines():
                if ln.strip() == "":
                    break
                if ":" in ln:
                    k, v = ln.split(":", 1)
                    if k.strip().lower() == "submission-kind":
                        parsed_kind = v.strip()
                        break
            if parsed_kind in {"new-witness", "tie-witness"}:
                errors.append(f"{sub_dir.name}: witness submission contains no data file besides HOW.md")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check submission metadata and hygiene.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--submission-dir", type=Path, help="Single submission folder to check.")
    group.add_argument("--how-file", type=Path, help="Single HOW.md file to check.")
    group.add_argument(
        "--submissions-root",
        type=Path,
        help="Root submissions/ directory containing <YYYY-MM-DD>-<slug>/ folders.",
    )
    args = parser.parse_args(argv)

    all_errors: list[str] = []
    if args.how_file is not None:
        all_errors.extend(check_how_md(args.how_file))
    elif args.submission_dir is not None:
        all_errors.extend(check_submission_dir(args.submission_dir))
    else:
        root: Path = args.submissions_root
        if not root.exists():
            print(f"PASS: no submissions directory at {root} (nothing to check).")
            return 0
        subdirs = [p for p in sorted(root.iterdir()) if p.is_dir()]
        if not subdirs:
            print(f"PASS: no submission folders under {root}.")
            return 0
        for sd in subdirs:
            for err in check_submission_dir(sd):
                all_errors.append(f"{sd.name}: {err}")

    if all_errors:
        for err in all_errors:
            print(f"FAIL: {err}")
        return 1

    print("PASS: submission metadata, AI disclosure, and file hygiene checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
