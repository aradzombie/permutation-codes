# Credits

Credit is kept in separate fields for every row. Do not merge them into one "author" cell.

These use the same names as `table/m_table.csv` and `HOW.md` in `SUBMISSION_FORMAT.md`.

| Role | CSV column | `HOW.md` header | Who or what it names |
| --- | --- | --- | --- |
| Original authors | `original_authors` | `Original-Authors` | The people who found or proved the mathematical result. |
| Source | `lb_source`, `ub_source` (kept apart) | `Source-Reference`, `Prior-Work-Credit` | The paper, data set, page, or record the bound came from: title, year, locator, and exact theorem or table entry. |
| Digitized by | `digitized_by` | `Digitized-By` | Who reconstructed or transcribed a checkable witness file (or `none`). |
| Submitter | `submitter` (`import` for baseline imports) | `Submitter` | The person who put the row in this table. |
| AI help | `ai_tools_used` | `AI-Tools-Used`, `AI-Disclosure` | Whether AI tools were used, and what each did. |
| Reviewer | `reviewer` | (set by a maintainer, never by the submitter) | The independent person who checked it. |
| Reuse terms | `notes` | `Reuse-Rights` | The license the data came under. |
| Changes | `notes` | `Prior-Work-Credit` | What changed from the source, if anything. |

## Rules

1. Original authors are never replaced by the submitter. If a result is classical or previously published, its original authors stay named, even when we reconstruct or re-verify a witness from scratch.
2. Every row separates `lb_source` and `ub_source`.
3. Nobody marks their own work as checked. The reviewer must be a different person from the submitter, and `VERIFIED` is set only by a maintainer. Two AI models agreeing is not independent review (`AI_POLICY.md`).
4. AI help is listed by tool and by task in `AI-Disclosure`. AI tools are not listed as authors of a mathematical result. For historical literature bounds, `ai_tools_used` is `unknown`; never guess a historical author's tools.
5. A correction or retraction keeps the old credit and adds who corrected it.

## Maintainer

Josh Means, with AI help from Claude (Anthropic), GPT (OpenAI), and Gemini (Google).

## Primary Literature Sources Cited in `table/m_table.csv`

All 29 staged witness files in `submissions/2026-12-30-initial-seed/witnesses/` were generated from scratch from mathematical definitions or from-scratch C++ search (zero external codebook downloads). Every published bound cited in `table/m_table.csv` credits its primary authors:

### Classical Sharply Transitive Groups and Singleton Bound
- **original_authors:** I. F. Blake, G. Cohen, and M. Deza (1979); P. Frankl and M. Deza (1977); M. Deza and S. A. Vanstone (1978).
- **lb_source:** I. F. Blake, G. Cohen, and M. Deza, "Coding with permutations", *Information and Control* 43(1):1-19 (1979) (`C_n`, `A_n`, `AGL(1, q)`, `PGL(2, q)`).
- **ub_source:** M. Deza and S. A. Vanstone, "Bounds for permutation arrays", *J. Statist. Plann. Inference* 2(2):197-209 (1978), Singleton bound `M(n, d) <= n! / (d - 1)!` (also P. Frankl and M. Deza, *J. Combin. Theory Ser. A* 22(3):352-360, 1977).
- **ai_tools_used:** `yes` on the 15 staged 2026 witness rows in `table/m_table.csv` and `table/history.csv` (explicit witness files generated from closed-form algebraic definitions using AI-assisted scripts written with Gemini and GPT; the underlying 1979 mathematical theorems themselves have `unknown` historical tool use).

### Exact Classification of M(6, 5) = 18
- **original_authors:** T. Klove (2000).
- **lb_source / ub_source:** T. Klove, "Classification of permutation codes of length 6 and minimum distance 5", *Proc. Int. Symp. Information Theory and Its Applications (ISITA)*, pp. 465-468 (2000).
- **ai_tools_used:** `unknown` (historical classification); explicit staged witness `PA_18_6_5.txt` constructed from scratch in 2026 by Josh Means with Gemini (`ai_tools_used: yes` on staged witness).

### Published Lower Bounds for Open Gaps
- **Smith and Montemanni (2012):** D. H. Smith and R. Montemanni, "A new table of permutation codes", *Designs, Codes and Cryptography* 63(2):241-253 (2012) - cited for `M(7, 4) >= 349`, `M(7, 5) >= 78`, `M(8, 5) >= 616`, `M(9, 6) >= 1512`.
- **Janiszczak and Staszewski (2008):** I. Janiszczak and R. Staszewski, "An improved bound for permutation arrays of length 10", Preprint 4, Institute for Experimental Mathematics, University of Duisburg-Essen (2008) - cited for `M(10, 9) >= 49`.
- **Janiszczak, Lempken, Ostergard, and Staszewski (2015):** I. Janiszczak, W. Lempken, P. R. J. Ostergard, and R. Staszewski, "Permutation codes invariant under isometries", *Designs, Codes and Cryptography* 75(3):497-507 (2015) - cited for `M(11, 9) >= 297`, `M(12, 11) >= 112`, `M(13, 11) >= 276`, `M(14, 13) >= 59`, `M(15, 13) >= 315`, `M(15, 14) >= 90`, `M(16, 14) >= 1376` (also compiled in Table 1 of Bereg, Levy, and Sudborough, arXiv:1511.04494 / *DCC* 86:1095-1111, 2018).
- **Bereg, Morales, and Sudborough (2017):** S. Bereg, L. Morales, and I. H. Sudborough, "Extending permutation arrays: improving MOLS bounds", *Designs, Codes and Cryptography* 83(3):661-683 (2017) - cited for `M(10, 7) >= 1504` (compiled in Table 1 of Bereg, Levy, and Sudborough, arXiv:1511.04494 / *DCC* 86:1095-1111, 2018).

### Tighter Published Upper Bounds for Open Gaps
- **Bruck and Ryser (1949):** R. H. Bruck and H. J. Ryser, "The nonexistence of certain finite projective planes", *Canadian Journal of Mathematics* 1(1):88-93 (1949) - excludes a projective plane of order 14, yielding `M(14, 13) <= 181` (and via shortening, `M(15, 13) <= 15 * 181 = 2715`).
- **Frankl and Deza (1977) / Bogaerts (2010):** P. Frankl and M. Deza, "On the maximum number of permutations with given maximal or minimal distance", *J. Combin. Theory Ser. A* 22(3):352-360 (1977) and M. Bogaerts, "New upper bounds for the size of permutation codes via linear programming", *Electronic Journal of Combinatorics* 17(1):#R135 (2010) - shortening inequality `M(n, d) <= n * M(n - 1, d)`, yielding `M(8, 5) <= 8 * 122 = 976`, `M(11, 9) <= 11 * 89 = 979`, and `M(15, 13) <= 15 * 181 = 2715`.
- **Lam, Thiel, and Swiercz (1989):** C. W. H. Lam, L. Thiel, and S. Swiercz, "The non-existence of finite projective planes of order 10", *Canadian Journal of Mathematics* 41(6):1117-1123 (1989) - excludes `M(10, 9) = 90`, yielding `M(10, 9) <= 89` (and via shortening, `M(11, 9) <= 11 * 89 = 979`).
- **Bogaerts and Dukes (2014):** M. Bogaerts and P. Dukes, "Semidefinite programming for permutation codes", *Discrete Mathematics* 326:34-43 (2014), DOI:10.1016/j.disc.2014.03.002 / arXiv:1212.1185 - cited for `M(7, 4) <= 535`.
- **Montemanni, Barta, and Smith (2014):** R. Montemanni, J. Barta, and D. H. Smith, "Permutation codes: a new upper bound for M(7,5)", *Proc. 2014 Int. Conf. on Informatics and Advanced Computing (ICIAC)*, pp. 1-3 (2014) - cited for `M(7, 5) <= 122` (and via shortening, `M(8, 5) <= 8 * 122 = 976`).

None of the cited authors have reviewed or endorsed this repository.

## Worked Credit Examples (`HOW.md`)

Use these four short templates to make sure every author, method, AI tool, and reviewer role stays cleanly separated.

### (a) Building on a starting entry from this table or a paper
```text
Submitter: Jane Doe
Original-Authors: Jane Doe (improved packing); starting core from D. H. Smith and R. Montemanni (2012)
Digitized-By: Jane Doe
Source-Reference: Original improvement over M(8,5) >= 616 (Smith and Montemanni, DCC 63(2):241-253, 2012)
Prior-Work-Credit: Started from staged witness submissions/2026-12-30-initial-seed/witnesses/PA_616_8_5.txt and repacked 8 orbits
AI-Tools-Used: no
AI-Disclosure: None
```

### (b) Using an existing published method from scratch
```text
Submitter: Alex Kim
Original-Authors: Alex Kim (new witness using contraction framework of S. Bereg, Z. Miller, L. G. Mojica, L. Morales, and I. H. Sudborough, 2019)
Digitized-By: Alex Kim
Source-Reference: Original construction; method from Bereg et al., DCC 87:2105-2128 (2019)
Prior-Work-Credit: Contraction method of Bereg et al. (2019), implemented from scratch without external codebooks
AI-Tools-Used: no
AI-Disclosure: None
```

### (c) AI-assisted search and verification
```text
Submitter: Sam Patel
Original-Authors: Sam Patel
Digitized-By: Sam Patel
Source-Reference: Original construction
Prior-Work-Credit: None (from scratch)
AI-Tools-Used: yes
AI-Disclosure: Claude (Anthropic) helped draft the C++ orbit-clique search script; I compiled and ran the search myself and verified the output with python -I -B verifier/verify.py --table-root .
```

### (d) Independent review (maintainers only - never in `HOW.md`)
Submitters never add `Reviewer:`, `Status: VERIFIED`, or `Verifier-Revision:` in `HOW.md` (the metadata checker rejects those headers). After an independent human reviewer who is not the submitter checks attribution and reruns `verifier/verify.py`, a maintainer promotes the witness to `table/witnesses/` and records the separate fields in `table/m_table.csv` and `table/history.csv`:
```text
original_authors: Sam Patel
submitter: Sam Patel
ai_tools_used: yes
status: VERIFIED
verifier_revision: <git-commit-or-tag>
reviewer: Independent Reviewer Name   # must differ from submitter
verified_utc: 2027-01-15
```

