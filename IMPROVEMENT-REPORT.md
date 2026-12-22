# Improvement report: 2026 Global AI Jobs Barometer

| | |
|---|---|
| Study | 2026 Global AI Jobs Barometer: Two futures for jobs in an AI era |
| Authors | PwC, 2026 |
| Version used | The full report with its methodology appendix and findings deck, June 2026, https://www.pwc.com/gx/en/services/ai/ai-jobs-barometer.html |
| Census score before | 3 of 7: method described; no code or data published |
| Census score after | 4 of 7: code written by the census project, not run on the job postings; mark "our code" |
| Date | 22 December 2026 |
| Done by | Claude Opus 5.6 (searches, plan, code and checks), under the census project's improvement protocol |
| Cost | 4.36 dollars at API list prices: 2.59 for the searches, plan, code and checks and 1.77 for the second check, both of 22 December |

## 1. Summary
The report finds that among US entry-level postings in the most AI-exposed quarter of occupations, "seniorised" roles
grew 35 percent from 2019 to 2025 and other roles fell 10 percent (page 13). PwC published no code and no data. This work
adds Python code for every step from the postings to that figure, which moves the study from 3 to 4 of 7: code now
exists, though it cannot be run without Lightcast's job postings.

## 2. What the authors published
Documents only: the report, a findings deck, a methodology appendix, eight sector reports and country editions.
Places searched on 22 December 2026:

- PwC's landing page: links to documents only.
- The eight sector reports and the US edition: no link to code or data. The energy report (page 7) says the data and
  method of PwC's index of AI exposure by industry are available upon request. That index is not used for the 35
  percent. Nothing was requested.
- GitHub, OSF, Zenodo, figshare and Hugging Face: nothing by PwC for this report.
- Harvard Dataverse: errors on this date. A search on 17 November 2026 found nothing.
- openICPSR: not searched. The site answered with an error.

## 3. What was improved
- `code/01_exposure.py` scores occupations by AI exposure in the five steps of the methodology appendix. It runs on
  public files, with the original matrix of Felten, Raj and Seamans (2021). PwC's updated matrix is not published.
- `code/02_counts.py` turns postings into counts by occupation, year, experience and skill.
- `code/03_seniorised.py` finds the skills that are new and traditionally senior, classifies the roles and computes the
  growth of the two groups (report, page 13). It also gives the new skills per occupation (deck, page 20).
- `code/04_printed_checks.py` tests how the report's rules can be read, with the numbers it prints.
- `out/layout.md` states the input files the code expects.

## 4. How it was checked
The agent that wrote the code ran these checks. A second agent (Opus 5.6) then ran everything again on the same day in a
separate copy, got the same files, and reread the passages of the documents behind each step. It corrected the
exposure step and the counts ("second check" below), and the evidence on what is "seniorised" (section 6). The main output was never run, so no result of the report moved.

- **Main output (35 and -10 percent): not run.** The postings are not public.
- **Execution test on made-up files: passed, 24 of 24 checks.** The results equal a second calculation posting by posting,
  written apart. Planted growth rates are recovered. No number from the made-up files is kept.
- **Errors planted in the code: 20 of 20 detected in the second check (12 of 12 before it).** One line was
  changed at a time in a copy.
- **Second check, corrections to the counts.** (1) The code told postings apart by their id, so postings with an empty or
  repeated id lost mentions of skills. It now counts each row as one posting. (2) Postings with no years of experience, and
  occupations with no exposure score, were left out without a word. The scripts now print how many. (3) A base year absent
  from the counts gave an empty result. The script now stops. Six new checks of the test fail on the earlier code.
- **Exposure step on public files: passed.** With the O*NET release of February 2020, the scores have a correlation of
  0.99999 with the 774 scores Felten, Raj and Seamans published. They fall on the same side of the top-quartile line for
  772 of 774 occupations. The largest difference is 0.04 standard deviations.
- **Second check, cause of the earlier difference (0.10).** It came from our code. Some occupations join several O*NET
  codes, and the code took the mean of their scores. One weighted mean over all the codes is closer to the published scores,
  and is now the default. For the 678 occupations with one code the difference is 0.003 at most. For the 96 with several it
  is 0.04 at most. The cause of that rest was found later the same day, in the check of another study: in the published
  scores some of these codes count more than once in the average. With O*NET of December 2025 the change moves no occupation into or out
  of the top quartile.
- **Exposure step against PwC: close, not equal.** PwC prints 6.85 for lawyers, and 0.974 on the 0 to 1 scale
  (methodology, page 6). The code gives 6.67 and 0.957 with O*NET of December 2025. The matrix is not PwC's, so no match
  was expected.
- **Arithmetic on printed numbers** (`out/checks.txt`): the two ratios on page 20 of the deck agree with their parts.
  The rest is evidence on the unstated rules, used in section 6.

## 5. What it does not do
- It does not reproduce the 35 percent or any other number of the report.
- It does not use PwC's exposure scores. With the original matrix, some other occupations would be in the top quartile.
- It does not cover the report's other findings: productivity, headcount and wages of companies, the split into
  professionalised and democratised jobs, the wage premium for AI skills.
- The report compares groups and does not estimate an effect of AI. The code does the same.
- The rule itself favors growth: an occupation with more entry-level postings in 2025 passes 10 mentions of a skill more
  easily. Part of the gap between the two groups can come from this. How much cannot be said without the postings.

## 6. Choices the paper does not state
All 21 are in `out/choices.tsv`, with the place in the documents and the reason. The ones that matter most:

- **What is "seniorised": the occupation.** The text on page 13 speaks of roles that require more than 10 new senior
  skills. The note under the figure speaks of a posting with 10 mentions of one skill. By the report's definition, a
  traditionally senior skill has 5 or fewer mentions in 2019 among all entry-level postings of the quartile. So few
  postings of 2019 could be seniorised one by one. The printed numbers favor the occupation (`out/checks.txt`, part 5).
  They do not prove it: the single posting is ruled out in three of the four cases computed there, and possible in one.
  Switch: `--unit posting`.
- **Threshold: more than 10 skills**, as in the text. Under the note's rule one skill is enough. Switch: `--min-skills 1`.
- **Quartiles: cut over occupations, each counted once.** The US edition (page 9) prints very unequal numbers of postings
  per quartile, which fits this.
- **O*NET codes that share an occupation: pooled into one weighted mean.** Switch: `--average`.
- **Postings with no years of experience: left out.** Switch: `--missing senior`.
- **O*NET release: December 2025.** The report names none.

## 7. How to get the data
- Job postings: Lightcast, by licence. Not obtained. No public file with skills and years of experience for US postings
  of both 2019 and 2025 is known to us.
- O*NET abilities: public, https://www.onetcenter.org/db_releases.html. Releases 24.2 and 30.1 were used.
- The original matrix and scores: public, https://github.com/AIOE-Data/AIOE.
- PwC's matrix and occupation scores: held by PwC, not published.

Whoever runs the code on the postings can compare with page 13. The main output matches if the two groups' postings of
2025 are within 4 percent of 1.35 and 0.90 times those of 2019, and the changes round to 35 and -10 percent.

## 8. How to run it
Python 3 with pandas, numpy and openpyxl. Run with Python 3.11.11, pandas 2.2.3 and numpy 1.26.4.

From the folder `improved/`:

```
python3 test/run_test.py
python3 code/04_printed_checks.py --out out/checks.txt
python3 code/01_exposure.py --abilities inputs/onet30_1/Abilities.txt --matrix inputs/aioe/AIOE_DataAppendix.xlsx --out out/scores_onet30_1.csv
python3 code/02_counts.py --postings postings.csv --out-postings n.csv --out-skills m.csv
python3 code/03_seniorised.py --scores out/scores_onet30_1.csv --counts n.csv --skills m.csv --out main.csv
```

The first two need nothing. The third needs the two public files, put in `inputs/` as `README.md` says. The last two need the postings.

## 9. Files
- `README.md`: what this is, where to get the original materials, how to run.
- `improved/` (the files of this work): `README.md`; `code/`, the four scripts and a helper; `out/`, the printed-number checks, the
  two comparisons of the exposure step with the published scores, the choices and the input layout; `test/`, the execution test and
  its result; `inputs/SOURCES.tsv`, the addresses and hashes of the public input files (the files themselves are not kept).
- Not kept: `out/scores_*.csv` (made by `01_exposure.py`, derived from a file that states no licence), and all input files.
