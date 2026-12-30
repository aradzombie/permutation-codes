# Contributing

Thank you for adding to the table. The steps below take you from a new result to a submission.

## 1. Check the live table

Open `table/m_table.csv` and look for your parameter pair `(n, d)`. If a row already exists with a better or equal verified/staged witness, check whether your submission supplies a strictly larger code, a missing witness for a literature bound, or a tighter proved upper bound. If your result improves an existing row, say so in your submission and name the row.

## 2. Make the witness file

Make the witness file in the format in `SUBMISSION_FORMAT.md` (`PA_<M>_<n>_<d>.txt`, 0-indexed permutations of `0..n-1`, 7-bit ASCII, LF line endings). The witness is the actual permutation array (not only its size) so that anyone can check it. Put it in a new folder `submissions/<YYYY-MM-DD>-<slug>/`, named as the format says.

## 3. Write `HOW.md`

Add a `HOW.md` next to the witness. It starts with the `Key: value` header lines listed in `SUBMISSION_FORMAT.md` (`Submitter`, `Affiliation`, `Date-UTC`, `Table`, `Submission-Kind`, `Target-Parameters`, `Original-Authors`, `Digitized-By`, `Source-Reference`, `Prior-Work-Credit`, `Reuse-Rights`, `AI-Tools-Used`, `AI-Disclosure`, `Verifier-Command`), then a blank line and notes on how to reproduce the result. Do not add `Status`, `Reviewer`, or `Verifier-Revision`; the checker rejects them, because only a maintainer sets those.

## 4. Run the checker yourself

Python 3 only, no other packages:

    python -I verifier/test_verifier.py
    python -I verifier/top2.py --self-test
    python -I verifier/verify.py --file submissions/<YYYY-MM-DD>-<slug>/PA_<M>_<n>_<d>.txt -n <n> -d <d> -m <M>
    python -I verifier/verify.py --table-root .
    python -I verifier/check_submission_meta.py --submissions-root submissions

Fix anything they report before you submit. These are the same checks the automatic CI workflow runs.

## 5. Submit

Open a pull request adding your folder under `submissions/<YYYY-MM-DD>-<slug>/` and fill in `.github/PULL_REQUEST_TEMPLATE.md`.

Not sure how to format a pull request or `HOW.md`? You are still very welcome to contribute - open a GitHub pull request or GitHub issue with your witness file along with a short note explaining how you constructed it and what starting objects or papers it builds on, and the maintainers will gladly help format it and ensure every author and prior work receives proper credit.

All changes to `main` are PR-only (branch protection is enabled at launch requiring pull requests, blocking force pushes, requiring the `Verify Math Record Table` status check, and enforcing these rules including administrators). A pull request that changes `verifier/` or `.github/workflows/` must not also change `table/` or `submissions/`. Keep code changes and data changes in separate pull requests.

## What happens next

1. The automatic check runs the checker on your files.
2. A maintainer reads your submission and reviews it.
3. A second person who is not the submitter checks it independently. Only then can a maintainer mark the row `VERIFIED` and promote the witness to `table/witnesses/`. Until then it stays `STAGED` or at the label it came in with (see `RULES.md`).
4. The table and `table/history.csv` are updated, and your name is credited as `submitter`.

## AI-use disclosure

If you used any AI tool at any step (finding the result, writing code, writing the witness, writing text), say so in `HOW.md` and in the pull request: which tool and version if known, and what it did. Set `AI-Tools-Used` to `yes` and describe it in `AI-Disclosure`. If you used none, write `AI-Tools-Used: no` and `AI-Disclosure: None`. The exact rules are in `AI_POLICY.md`. A submission with no disclosure goes back for correction. Using AI help is allowed; hiding it is not.

Two AI models agreeing is not independent checking. A person who did not submit the row confirms it.

## Credit

Name the original authors of any result you did not find yourself, and the source. Do not put your name where theirs belongs. See `CREDITS.md`.

## Why we ask about credit

On one of my first covering-array submissions to another public table, I missed credits. I used AI to help prepare the arrays and the submission, and we skipped a final check against that table's credit rules, so rows built on other people's constructions went out with only my name. When I spotted it, I sent a row-by-row correction, and the table's maintainer applied it. Now, before I send anything, I compare each row with its source and check whose names should go alongside mine.

That's why we ask before we list a result here: which construction or entry did you start from, who made it, and what did you change? If you're unsure, send what you know, and we'll help trace the credit together.

Josh Means

## Corrections and retractions

If you think a row is wrong, open an issue with: the row, what is wrong, and a way to see it (a failing check, a counter-example, or a reference). If you want a row you submitted to be withdrawn, open an issue and say so. A maintainer marks it `RETRACTED`, keeps a history entry, and logs the reason, date, old digest, and replacement (`RULES.md`). Rows are not silently deleted.

## License

By submitting you agree that your code is MIT and your data and witness files are CC BY 4.0, as set out in `LICENSE`.
