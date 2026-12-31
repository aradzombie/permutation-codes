Submitter: Josh Means
Affiliation: Independent
Date-UTC: 2026-12-30
Table: permutation-codes
Submission-Kind: tie-witness
Target-Parameters: M(7,4) >= 349
Original-Authors: D. H. Smith and R. Montemanni (2012) (published lower bound M(7,4) >= 349); Josh Means (explicit from-scratch witness)
Digitized-By: Josh Means with Gemini (Google)
Source-Reference: D. H. Smith and R. Montemanni, Designs, Codes and Cryptography 63(2):241-253 (2012), Table 1 (LB 349)
Prior-Work-Credit: None (constructed 100% from scratch; Smith and Montemanni 2012 LB 349 used strictly as a comparison target)
Reuse-Rights: Original-Work-CC-BY-4.0
AI-Tools-Used: yes
AI-Disclosure: Gemini (Google) wrote and ran the from-scratch C++17 search engine (m74_engine.cpp: 46 subgroup quotients plus 7.0M exact bitset LNS neighborhoods) and independent C++ checker; Grok (xAI) independently recounted all 349 permutations and all 60,726 pairwise Hamming distances; re-checked locally with python -I -B verifier/verify.py --table-root .
Verifier-Command: python -I -B verifier/verify.py --file submissions/2026-12-30-gemini-m74-349/PA_349_7_4.txt -n 7 -d 4 -m 349

## Construction and Reproduction Notes

This submission supplies an explicit, downloadable, 7-bit ASCII, LF-terminated witness `PA_349_7_4.txt` achieving `M(7, 4) >= 349`, matching the published lower bound of D. H. Smith and R. Montemanni (*Designs, Codes and Cryptography* 63(2):241-253, 2012, Table 1) and superseding the earlier staged `M = 344` witness (`E009`).

- **Method:** Pure from-scratch C++17 search (`m74_engine.cpp`) sweeping 46 subgroup quotients of `S_7` followed by 7.0M exact bitset large-neighborhood search (LNS) destroy-and-repack neighborhoods, with zero external permutation arrays or outside code.
- **Verification:** Passed `verifier/verify.py` (`M = 349`, `n = 7`, `min_hd = 4`, SHA-256 `ce41d5df4c1e504fc9918061bfe440adbecd01ab583146e5e3b15dea944185d8`), an independent C++ pairwise checker, and an independent recount by Grok (xAI) across all 60,726 unordered pairs. Remains `STAGED` awaiting independent human review.
