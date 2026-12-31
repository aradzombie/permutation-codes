# Permutation Codes M(n, d)

Permutation Codes `M(n, d)` is a public table of lower and upper bounds for permutation codes (also called permutation arrays), where every witness file listed here can be checked from scratch by a short program.

A permutation code `PA(M; n, d)` is a set of `M` permutations of `{0, 1, ..., n - 1}` such that every two distinct permutations differ in at least `d` coordinates (Hamming distance `>= d`). `M(n, d)` denotes the largest possible size `M` for fixed `(n, d)`.

Version of the shared standard: 0.1 (draft). Table data version: 0.1.0 (initial staged seed, 2026-12-30).

## The table

- [`table/m_table.csv`](table/m_table.csv): one row per parameter pair `(n, d)`. Columns are defined in `SUBMISSION_FORMAT.md`, with four extra staging columns (`staged_m`, `staged_witness`, `staged_sha256`, `staged_check`) matching the shared staging pattern used across this table family.
- [`table/history.csv`](table/history.csv): append-only ledger of bounds and witness records (preserving earlier holders, original authors, and any retractions).
- Witness files (the actual permutation arrays) are plain 7-bit ASCII text files in `submissions/2026-12-30-initial-seed/witnesses/`. All 29 initial witnesses are **staged**: our deterministic verifier passes every file, but no independent human reviewer has checked them yet, so zero rows are marked `VERIFIED`.
- Where a staged witness has size `staged_m < lb` (for example, `M(10, 7)` has published lower bound `1504` and a staged from-scratch witness of size `1008`), `lb` always records the strongest known published lower bound with its primary citation in `lb_source`, while `staged_m` records the exact checked size of the downloadable witness file. Both appear in `table/history.csv`.

### The two best holders

Every row in the history view shows two results, so you can see who holds the best bound and who they beat (or the best distinct holder below them):

| Column | What it holds |
| --- | --- |
| **Record** | the best result: its value, who holds it, and the date |
| **Best by someone else** | the best result by a different person from the record holder: value, who, date |

If the record holder beats their own record, their earlier results move to the history, and the second column still shows the best result by another person. When only one holder has a result on a row, the second column says so. The full history of every row stays in `table/history.csv`, so no earlier record disappears.

## Check it

Needs Python 3 and nothing else (standard library only). From the top folder of this repository:

    python -I verifier/test_verifier.py
    python -I verifier/top2.py --self-test
    python -I verifier/verify.py --table-root .
    python -I verifier/top2.py --history table/history.csv
    python -I verifier/check_submission_meta.py --submissions-root submissions

To verify a single witness file directly:

    python -I verifier/verify.py --file submissions/2026-12-30-initial-seed/witnesses/PA_42_7_6.txt -n 7 -d 6 -m 42

`verifier/verify.py --table-root .` reads `table/m_table.csv`, `table/history.csv`, and every `STAGED` or `VERIFIED` witness file, checks 7-bit ASCII and LF hygiene, verifies every SHA-256 digest, and recomputes every pairwise Hamming distance, Singleton bound, and monotonicity condition from scratch. It exits with `0` only if every check passes.

## Status labels

| Label | Meaning |
| --- | --- |
| `VERIFIED` | A witness file is stored in `table/witnesses/`, the checker and CI accept it, and an independent reviewer has checked it. Only a maintainer sets this label. None yet in v0.1.0. |
| `STAGED` | Checked by the submitter/builder, awaiting independent review. A witness is stored under `submissions/` and `verifier/verify.py` passes it, but it is not yet promoted to `table/witnesses/`. `staged_witness` is filled. Not `VERIFIED`. |
| `CITED` | A published bound from primary literature, with a named source. No witness is stored, and our checker has not confirmed it. |
| `OPEN` | An open bound gap or challenge backed by a dated search and precise unknown. |
| `RETRACTED` | Was listed and later found invalid or misattributed. The history is kept, with the reason. |

The exact rules for these labels are in `RULES.md` and `SUBMISSION_FORMAT.md`. If this README and those files disagree, those files win.

## Submit

1. Read `CONTRIBUTING.md`.
2. Make a witness file (`PA_<M>_<n>_<d>.txt`, 0-indexed permutations of `0..n-1`, 7-bit ASCII, LF endings) and a `HOW.md` in a new folder `submissions/<YYYY-MM-DD>-<slug>/`, in the format in `SUBMISSION_FORMAT.md`.
3. Run all checkers yourself under `python -I`.
4. Open a pull request using `.github/PULL_REQUEST_TEMPLATE.md`.

Newcomers are always welcome: if you have a valid permutation code witness but are unsure how to format a pull request or `HOW.md`, open a GitHub pull request or GitHub issue with your witness file and a short note on how you built it and what starting objects or papers it builds on, and the maintainers will happily help format it and make sure every author and prior work gets proper credit.

Note: `.github/ISSUE_TEMPLATE/` is intentionally omitted for v0.1; standard submissions use pull requests following `SUBMISSION_FORMAT.md` (matching `difference-sets`). All changes to `main` are **PR-only** (no direct pushes, no force pushes). At initial public launch, GitHub branch protection is enabled on `main` requiring pull requests, blocking force pushes, requiring the `Verify Math Record Table` status check to pass, and enforcing these rules including administrators.

## Credits

Every row separates `original_authors`, `lb_source`, `ub_source`, `digitized_by`, `submitter`, `ai_tools_used`, and `reviewer`. Classical algebraic bounds and literature bounds credit their original authors (Bruck and Ryser 1949; Frankl and Deza 1977; Deza and Vanstone 1978; Blake, Cohen, and Deza 1979; Lam, Thiel, and Swiercz 1989; Klove 2000; Janiszczak and Staszewski 2008; Bogaerts 2010; Smith and Montemanni 2012; Bogaerts and Dukes 2014; Montemanni, Barta, and Smith 2014; Janiszczak, Lempken, Ostergard, and Staszewski 2015; Bereg, Morales, and Sudborough 2017; Bereg, Levy, and Sudborough 2018). See `CREDITS.md` (including worked `HOW.md` credit examples).

## Corrections and maintainer guides

- [`CORRECTIONS.md`](CORRECTIONS.md): public log of post-release corrections, attribution fixes, and retractions.
- [`MAINTAINER-REPLIES.md`](MAINTAINER-REPLIES.md): maintainer reply templates for helping contributors with formatting, credit, and verifier failures.

## License

Code: MIT. Table data and witness files: CC BY 4.0. Data that came to us under another license keeps that license. See `LICENSE`.

## AI use

AI tools may help, and their use must be disclosed in every submission. See `AI_POLICY.md`.

## Other tables in this family

Each table has its own repository and follows the same standard.

- Permutation codes: https://github.com/aradzombie/permutation-codes
- Difference triangle sets: https://github.com/aradzombie/difference-triangle-sets
- Difference sets and circulant weighing matrices: coming soon

## Maintainer

Josh Means. AI help from Claude (Anthropic), GPT (OpenAI), and Gemini (Google).

To cite this table, see `CITATION.cff`.
