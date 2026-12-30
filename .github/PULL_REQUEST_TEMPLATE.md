## What this changes

- [ ] Data only (table rows and witness files)
- [ ] Code only (checker, tests, CI)

Code changes and data changes go in separate pull requests.

Parameter set(s) or file(s) changed: <FILL IN>

Kind (`Submission-Kind`): <new-witness | tie-witness | imported-citation | correction>
(Only a maintainer sets `VERIFIED`.)

## Checklist: format

- [ ] My files are in a new folder `submissions/<YYYY-MM-DD>-<slug>/` and follow `SUBMISSION_FORMAT.md`.
- [ ] `HOW.md` starts with all 14 required `Key: value` header lines, and has no `Status`, `Reviewer`, or `Verifier-Revision` line.
- [ ] This pull request changes data only, or code only (not both).
- [ ] `lb_source` and `ub_source` are filled in separately.
- [ ] Files are plain 7-bit ASCII text with LF line endings and no local file paths.

## Checklist: checking

- [ ] I ran `python -I verifier/test_verifier.py`, `python -I verifier/top2.py --self-test`, `python -I verifier/verify.py --table-root .`, and `python -I verifier/check_submission_meta.py --submissions-root submissions` myself and all passed.
- [ ] `Verifier-Command` in `HOW.md` is the command I ran.
- [ ] I compared like with like, as `RULES.md` says (same parameters `(n, d)`, Hamming metric).
- [ ] If this improves an existing row, I named that row and the old value.

## Checklist: credit

- [ ] `Original-Authors`, `Source-Reference`, `Prior-Work-Credit`, `Submitter`, and the AI fields are filled in separately (`CREDITS.md`).
- [ ] Lower-bound and upper-bound sources are kept apart (`lb_source`, `ub_source`).
- [ ] If the data came from another source, `Reuse-Rights` names its license and `Prior-Work-Credit` lists what I changed.
- [ ] I did not mark my own work `VERIFIED` or name myself as reviewer.

## Checklist: AI use

- [ ] `AI-Tools-Used` and `AI-Disclosure` are in `HOW.md` (`no` and `None` if no AI was used).
- [ ] The disclosure says what I checked myself, not only what the tool did.
- [ ] I did not include private prompts, credentials, or correspondence.

## Checklist: license

- [ ] My code is MIT and my data and witness files are CC BY 4.0, or I said otherwise below.

## Notes for the reviewer

<ANYTHING ELSE>
