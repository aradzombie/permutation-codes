Submitter: Josh Means
Affiliation: Independent
Date-UTC: 2026-12-30
Table: permutation-codes
Submission-Kind: tie-witness
Target-Parameters: 29 initial permutation code witnesses for M(n, d) across n=4..16 (16 exact optima, 4 matching open-gap literature lower bounds, 9 from-scratch open-gap witnesses below published lower bounds)
Original-Authors: Classical and published bounds credited per row in table/m_table.csv (Blake, Cohen, and Deza 1979; Klove 2000; Smith and Montemanni 2012; Janiszczak, Lempken, Ostergard, and Staszewski 2015; Bereg, Morales, and Sudborough 2017)
Digitized-By: Josh Means with Gemini (Google) and GPT (OpenAI) - all 29 witnesses generated from scratch from algebraic definitions or C++ search without external codebook downloads
Source-Reference: Primary literature bounds cited per row in table/m_table.csv and CREDITS.md (Bruck-Ryser 1949; Frankl-Deza 1977; Deza-Vanstone 1978; Blake-Cohen-Deza 1979; Lam-Thiel-Swiercz 1989; Klove 2000; Janiszczak-Staszewski 2008; Bogaerts 2010; Smith-Montemanni 2012; Bogaerts-Dukes 2014; Montemanni-Barta-Smith 2014; Janiszczak-Lempken-Ostergard-Staszewski 2015; Bereg-Morales-Sudborough 2017; Bereg-Levy-Sudborough 2018)
Prior-Work-Credit: Classical sharply transitive group definitions of Blake, Cohen, and Deza (1979) (C_n, A_n, AGL(1,q), PGL(2,q)) for the 15 algebraic optima; group-contraction and coset-clique frameworks of Smith and Montemanni (2012) and Bereg, Miller, Mojica, Morales, and Sudborough (2019) implemented from scratch for the contraction/coset witnesses; pure from-scratch local/orbit search for M(6,5)=18, M(7,4)=344, M(7,5)=78, and M(10,9)=30 (zero external codebook files downloaded)
Reuse-Rights: Original-Work-CC-BY-4.0
AI-Tools-Used: yes
AI-Disclosure: Gemini (Google) and GPT (OpenAI) wrote the algebraic group enumerators, from-scratch C++ orbit/contraction/LNS search programs, and Python verifier scripts; Claude (Anthropic) ran an independent Python check on the initial 13 classical seeds. All 29 witness files were re-checked deterministically with verifier/verify.py and broken-copy negative controls. No independent human reviewer has reviewed these files yet, so every row remains STAGED (none VERIFIED).
Verifier-Command: python -I -B verifier/verify.py --table-root .

## Construction and Reproduction Notes

This initial staged bundle supplies 29 clean, 7-bit ASCII, LF-terminated permutation codebook witnesses under `witnesses/PA_<M>_<n>_<d>.txt`:

1. **15 classical sharply transitive group optima (Blake, Cohen, and Deza 1979 - algebraic definitions enumerated from scratch):**
   - Cyclic groups `C_4`, `C_5`; alternating groups `A_4`, `A_5`; affine groups `AGL(1, q)` for `q in {5, 7, 8, 9, 11}`; projective groups `PGL(2, q)` for `q in {5, 7, 8, 9, 11, 13}`.
   - Generated directly from closed-form algebraic group definitions over finite fields `GF(q)` without external data files (matching `CREDITS.md` worked example (b)).
2. **4 pure from-scratch local and orbit-search witnesses (zero external codebooks):**
   - `PA_18_6_5.txt` (`M(6, 5) = 18`, matches Klove 2000) via LNS destroy-and-exact-repack clique search.
   - `PA_344_7_4.txt` (`M(7, 4) >= 344`, below SM12 349) via conjugation-invariant `C_3` weighted orbit clique.
   - `PA_78_7_5.txt` (`M(7, 5) >= 78`, matches Smith and Montemanni 2012) via conjugation-invariant `C_6` weighted orbit clique.
   - `PA_30_10_9.txt` (`M(10, 9) >= 30`, below JS08 49) via `C_5` coset clique in `S_10`.
3. **10 group-orbit and contraction witnesses implementing published algebraic frameworks from scratch (zero external codebooks; matching `CREDITS.md` worked example (b)):**
   - Matching published lower bounds: `PA_616_8_5.txt` (`AGL(1, 8)` 11-orbit exact clique, matches Smith and Montemanni 2012), `PA_1512_9_6.txt` (`PGammaL(2, 8)` 3-orbit `PGL(2, 8)`, matches Smith and Montemanni 2012), and `PA_297_11_9.txt` (1-contraction of `PGL(2, 11)` + `T_11`-orbit exact clique, matches Janiszczak, Lempken, Ostergard, and Staszewski 2015).
   - Below published literature lower bounds (recorded alongside stronger `CITED` bounds in `table/m_table.csv` and `table/history.csv`): `PA_1008_10_7.txt` (`PGL(2, 8)` 2-orbit coset clique in `S_10`), `PA_34_12_11.txt`, `PA_216_13_11.txt`, `PA_37_14_13.txt`, `PA_165_15_13.txt`, `PA_48_15_14.txt`, and `PA_560_16_14.txt` (1- and 2-contractions of `AGL(1, q)` and `PGL(2, q)` following the contraction framework of Bereg, Miller, Mojica, Morales, and Sudborough, *DCC* 87:2105-2128, 2019).

All 29 files remain `STAGED` pending independent human review before promotion to `table/witnesses/` and `status=VERIFIED`.
