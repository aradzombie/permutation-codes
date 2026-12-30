# Official Submission and Data Format Specification (Permutation Codes v0.1)

This specification defines the machine-checkable file, CSV, witness, and provenance formats for the Permutation Codes `M(n, d)` repository, aligned with `RULES.md`, `AI_POLICY.md`, and the shared Official Open Math Tables standard.

---

## 1. Repository Layout

```text
<repo-root>/
  README.md
  RULES.md
  AI_POLICY.md
  SUBMISSION_FORMAT.md
  CONTRIBUTING.md
  CREDITS.md
  CITATION.cff
  LICENSE               # Code: MIT; Data and Witnesses: CC BY 4.0
  llms.txt
  .github/
    workflows/verify.yml
    PULL_REQUEST_TEMPLATE.md
  table/
    m_table.csv         # Canonical current-best and staged-witness index
    history.csv         # Append-only immutable ledger (ACTIVE / SUPERSEDED / RETRACTED)
    witnesses/          # Maintainer-promoted VERIFIED witness files (once reviewed)
  submissions/
    <YYYY-MM-DD>-<slug>/
      HOW.md            # Mandatory provenance, attribution, reuse rights, and AI disclosure
      witnesses/        # Plain-text witness file(s) PA_<M>_<n>_<d>.txt
  verifier/
    verify.py           # Zero-dependency Python 3.12+ exact math verifier (runs under `python -I`)
    check_submission_meta.py  # Shared metadata, AI-disclosure, and file-hygiene checker
    top2.py             # Deterministic Top-2 distinct-holder display and self-test
    test_verifier.py    # Mandatory positive + broken-copy negative-control self-tests
```

---

## 2. Separation of Roles and Verification Status Tiers

Per `RULES.md` and `AI_POLICY.md`, **original authors, submitter, AI assistance, and independent maintainer verification are always recorded separately**, and **submitters never mark their own work `VERIFIED`**.

- **Submitter PRs** add ONLY a folder under `submissions/<YYYY-MM-DD>-<slug>/` containing plain-text witness file(s) and `HOW.md`. Submitter PRs MUST NOT modify `verifier/` or `.github/workflows/` in the same PR.
- **Maintainer promotion** reruns `verifier/verify.py` on the exact bytes, checks attribution and reuse rights, obtains an independent human review (`reviewer != submitter`), and promotes the witness into `table/witnesses/` and `table/m_table.csv` with `status=VERIFIED`.

Every row in `table/m_table.csv` MUST carry exactly one `status` value:

| Status | Meaning | Requirements |
| --- | --- | --- |
| `VERIFIED` | An explicit, downloadable witness file is stored in `table/witnesses/` and passed both CI and independent human review. | Non-empty `witness_file` under `table/witnesses/`, exact lowercase 64-hex `sha256`, `verifier_revision`, `reviewer` (`!= submitter`), and `verified_utc`. Assigned by maintainers only. |
| `STAGED` | Checked by the submitter/builder and stored under `submissions/`, awaiting independent human review. Not `VERIFIED`. | Empty `witness_file`, `sha256`, `verifier_revision`, `reviewer`, `verified_utc`; populated `staged_m` (`<= lb`), `staged_witness` under `submissions/`, exact 64-hex `staged_sha256`, and `staged_check`. |
| `CITED` | A published bound from primary literature, with no witness file stored yet. | Empty witness and staging columns; MUST cite primary source(s) separately in `lb_source` and `ub_source`. |
| `OPEN` | An open challenge backed by a dated search and precise unknown. | Empty witness and staging columns; `notes` records dated search/status. |
| `RETRACTED` | A previously listed entry later shown invalid or misattributed. Kept in `table/history.csv`. | Logged with reason, date, old digest, and replacement row. |

---

## 3. Canonical Table CSV Columns (`table/m_table.csv`)

All tables use 7-bit ASCII (UTF-8 compatible), LF (`\n`) line endings only, RFC 4180 CSV, with the 18 shared standard columns plus 4 staging columns:

1. `n`: Permutation length (`n >= 1`).
2. `d`: Minimum pairwise Hamming distance (`1 <= d <= n`).
3. `lb`: Strongest supported lower bound for `M(n, d)`.
4. `ub`: Strongest supported upper bound for `M(n, d)` (never larger than the Singleton bound `n! / (d - 1)!` when known; empty only if unspecified).
5. `optimality`: `PROVED_OPTIMAL` (requires `lb == ub` plus a checkable proof or primary reference for both sides) or `OPEN`.
6. `status`: `VERIFIED`, `STAGED`, `CITED`, `OPEN`, or `RETRACTED`.
7. `witness_file`: Relative POSIX path under `table/witnesses/` for `VERIFIED` rows; empty otherwise.
8. `sha256`: Exact 64-character lowercase SHA-256 hex digest of `witness_file` for `VERIFIED` rows; empty otherwise.
9. `lb_source`: Primary citation/credit for `lb`, with stable locator. **Always separate from `ub_source`.**
10. `ub_source`: Primary citation/credit for `ub`, with stable locator.
11. `original_authors`: Authors of the underlying mathematical construction/result (kept separate from `digitized_by` and `submitter`).
12. `digitized_by`: Who reconstructed or transcribed the checkable witness (or `none`).
13. `submitter`: Public name or handle of the contributor who submitted the file/update (or `import`).
14. `ai_tools_used`: `yes`, `no`, or `unknown` (for historical literature rows only; never guessed).
15. `verifier_revision`: Git commit hash or verifier version tag that certified a `VERIFIED` row (empty otherwise).
16. `reviewer`: Independent human reviewer who checked attribution and reran verification (empty unless `VERIFIED`; never equal to `submitter`).
17. `verified_utc`: ISO-8601 date (`YYYY-MM-DD`) of maintainer verification (empty unless `VERIFIED`).
18. `notes`: Short factual provenance, equivalence status, reuse rights, and changes made (zero local paths or private info).
19. `staged_m`: Exact checked size `M` of the staged witness (`1 <= staged_m <= lb`) for `STAGED` rows; empty otherwise.
20. `staged_witness`: Relative POSIX path under `submissions/` for `STAGED` rows; empty otherwise.
21. `staged_sha256`: Exact 64-character lowercase SHA-256 hex digest of `staged_witness` for `STAGED` rows; empty otherwise.
22. `staged_check`: Short record of the local deterministic checker run for `STAGED` rows; empty otherwise.

### 3B. Append-Only Ledger (`table/history.csv`)

Every repository maintains an append-only `table/history.csv` with columns:

`entry_id,parameter_key,value,record_state,supersedes_entry_id,status,witness_file,sha256,original_authors,digitized_by,submitter,ai_tools_used,verifier_revision,reviewer,event_utc,event_reason`

- `parameter_key`: `M(<n>;<d>)` (for example `M(7;5)`).
- `record_state`: `ACTIVE`, `SUPERSEDED`, or `RETRACTED`.
- Superseding a prior bound marks the prior entry `SUPERSEDED` (never deleting it) and appends the new `ACTIVE` row referencing `supersedes_entry_id`. Retracting an invalid entry marks it `RETRACTED` and restores the prior valid record.

---

## 4. Mandatory Submission Provenance (`submissions/<YYYY-MM-DD>-<slug>/HOW.md`)

Every pull request submitting a witness or literature update MUST include `HOW.md` starting with these 14 `Key: value` header lines, followed by a blank line and reproduction notes:

```text
Submitter: <Public name or handle>
Affiliation: <Institution or Independent>
Date-UTC: <YYYY-MM-DD>
Table: permutation-codes
Submission-Kind: <new-witness | tie-witness | imported-citation | correction>
Target-Parameters: <e.g., M(7,6) >= 42>
Original-Authors: <Original mathematical authors/construction credit>
Digitized-By: <Who transcribed/reconstructed the witness, or "None">
Source-Reference: <Primary citation, DOI/URL, and precise theorem/entry, or "Original construction">
Prior-Work-Credit: <Starting objects or papers transformed/built upon, or "None (from scratch)">
Reuse-Rights: <e.g., CC-BY-4.0 | Public-Domain | Original-Work-CC-BY-4.0>
AI-Tools-Used: <yes | no | unknown>
AI-Disclosure: <Tools/versions, role, and what was independently checked; or "None" if AI-Tools-Used is no>
Verifier-Command: <Exact local python -I command run by submitter>
```

Forbidden in `HOW.md` (automatically rejected by `verifier/check_submission_meta.py`):
- Any self-verification header (`Status:`, `Reviewer:`, `Verifier-Revision:`, `Verified-UTC:`, `Verified-By:`).
- Missing `AI-Tools-Used` or `AI-Disclosure`, or inconsistent pairs.
- Local filesystem paths, credentials, private prompts, or correspondence.
- Executable code, scripts, notebooks, archives, or binary files inside `submissions/` or `table/`.

---

## 5. Hygiene, Security, and Witness Format (`PA_<M>_<n>_<d>.txt`)

- **Passive data only:** Witness files, CSVs, and `HOW.md` are plain 7-bit ASCII text with LF (`\n`) line endings only (no CR/CRLF, no UTF-8 BOM).
- **Isolated verification:** Verifiers run under `python -I -B` using Python 3.12+ standard library only, zero network access.
- **Code/data PR separation:** Any PR modifying `verifier/` or `.github/workflows/` MUST NOT simultaneously modify `table/` or `submissions/`.
- **Witness format:**
  - Filename: `PA_<M>_<n>_<d>.txt`.
  - Comment header lines start with `#` (parameters, original authors, submitter, `AI-Tools-Used`, construction notes).
  - Body: exactly `M` non-comment lines; each line contains `n` space-separated integers forming a permutation of `0 .. n-1`.
  - Exact check: all `M` lines are valid permutations of `0..n-1`, all distinct, with pairwise Hamming distance `>= d`.
  - Equivalence (`RULES.md`): row order and uniform coordinate or symbol relabeling preserve Hamming distance; a different file hash never proves inequivalence.
