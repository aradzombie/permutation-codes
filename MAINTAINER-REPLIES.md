# Maintainer Reply Templates

Kind, clear, and practical reply templates for reviewing submissions. Always thank contributors for their time, keep feedback concrete and respectful, and make the next step easy.

---

## (a) Wrong format or unformatted submission

> Thank you so much for sharing this permutation code for `M(<n>, <d>)`! We really appreciate you taking the time to contribute.
>
> You do not need to wrestle with the repository formatting alone. To pass our automatic checks, a submission needs two plain-text (7-bit ASCII, LF line endings) files inside `submissions/<YYYY-MM-DD>-<slug>/`:
> 1. Your codebook saved as `witnesses/PA_<M>_<n>_<d>.txt` (0-indexed permutations of `0..<n-1>`, one per line).
> 2. A short `HOW.md` file with the header below.
>
> Here is a pre-filled `HOW.md` template you can copy, adjust, and reply with (or let us know the details and we will gladly format it for you):
>
> ```text
> Submitter: <Your name or handle>
> Affiliation: <Institution or Independent>
> Date-UTC: <YYYY-MM-DD>
> Table: permutation-codes
> Submission-Kind: new-witness
> Target-Parameters: M(<n>,<d>) >= <M>
> Original-Authors: <Your name, or original authors if reproducing/building on prior work>
> Digitized-By: <Your name, or None>
> Source-Reference: <Original construction, or paper/DOI/table entry>
> Prior-Work-Credit: <Starting codebook/paper built upon, or None (from scratch)>
> Reuse-Rights: Original-Work-CC-BY-4.0
> AI-Tools-Used: <yes or no>
> AI-Disclosure: <Tools used and what you checked yourself, or None>
> Verifier-Command: python -I -B verifier/verify.py --file submissions/<YYYY-MM-DD>-<slug>/witnesses/PA_<M>_<n>_<d>.txt -n <n> -d <d> -m <M>
>
> Short note on how the code was constructed and checked.
> ```
>
> Once those two pieces are in place, our deterministic verifier will check every permutation automatically. Thanks again for contributing!

---

## (b) Missing or unclear credit

> Thank you for submitting your result for `M(<n>, <d>)`! Everything on the math side is appreciated, and we just need one small update to the credit lines in `HOW.md` before we can move forward.
>
> In your submission for `<entry/parameter>`, `<Source-Reference / Prior-Work-Credit / Original-Authors>` currently leaves out or uses a placeholder for the earlier paper or starting codebook that this work builds on. Crediting starting objects, methods, and earlier authors keeps the mathematical trail honest and helps the whole field build on each other's work together - and your own contribution still stays clearly credited as `Submitter` and in the construction notes.
>
> Could you update `Original-Authors`, `Source-Reference`, and `Prior-Work-Credit` in `HOW.md` with the specific authors and starting entry/paper (or state `None (from scratch)` if constructed completely from scratch)? There are four short worked examples in `CREDITS.md` if helpful. Happy to help fill in exact citations if you share a link or title!

---

## (c) Bad math or failed verifier check

> Thank you for putting work into `M(<n>, <d>)` and sharing your candidate codebook!
>
> When we ran our deterministic verifier on `<filename>`, it flagged a check failure:
> - **Reported error:** `<exact verifier error, e.g., DISTANCE_VIOLATION pair=(i,j) hd=4 < d=5 or NOT_A_PERMUTATION line=k>`
>
> You can reproduce this exact check locally with Python 3 (no extra packages needed):
>
> ```bash
> python -I -B verifier/verify.py --file <path-to-file> -n <n> -d <d> -m <M>
> ```
>
> Note that rows must be 0-indexed permutations of `0..<n-1>` (not `1..<n>`), with no duplicates and pairwise Hamming distance at least `<d>`. If this was a formatting or indexing slip, or if you repair the conflicting pair(s) and re-run the command above until it prints `PASS`, please push an update or reply with the repaired file and we will gladly re-check it!
