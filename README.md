# Improvement of "2026 Global AI Jobs Barometer" (PwC)

PwC, 2026. Report with a methodology appendix and a findings deck, June 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. PwC published no code and no data.
The census project wrote Python code from PwC's documents for every step from job postings to the figure on seniorised roles (our code, not run
on the job postings, which are Lightcast's and sold under licence). It adds checks on public files and a test on made-up files. Everything is in
`improved/`. It holds none of PwC's materials and no input data.

## Where to get the original materials

- **The report, the methodology appendix, the findings deck and the sector reports** (PwC, all rights reserved):
  https://www.pwc.com/gx/en/services/ai/ai-jobs-barometer.html. PwC published no code and no data. Section 2 of the report lists the places searched.
- **The US edition** (only needed for `04_printed_checks.py --us`): https://www.pwc.com/gx/en/issues/artificial-intelligence/job-barometer/aijb-2026-us.pdf.
- **O*NET abilities** (public, CC BY 4.0): the database release 30.1 of December 2025, https://www.onetcenter.org/dl_files/database/db_30_1_text.zip,
  and release 24.2 for the comparison with the published scores, https://www.onetcenter.org/dl_files/database/db_24_2_text.zip.
  Take `Abilities.txt` from the zip.
- **Original matrix and occupation scores of Felten, Raj and Seamans (2021)** (public, no licence stated, the authors ask for a citation):
  https://github.com/AIOE-Data/AIOE, file `AIOE_DataAppendix.xlsx`.
- **Job postings** (Lightcast, by licence, not public): needed for `02_counts.py` and `03_seniorised.py`. The layout is in `improved/out/layout.md`.
- **PwC's own ability matrix and scores**: held by PwC, not published.

Addresses, dates and hashes of the public files are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3 with pandas, numpy and openpyxl. From `improved/`, with the public files in `inputs/` (`inputs/aioe/AIOE_DataAppendix.xlsx`,
`inputs/onet30_1/Abilities.txt`, `inputs/onet24_2/Abilities.txt`):

    python3 test/run_test.py                  # made-up files, needs no input
    python3 code/04_printed_checks.py --out out/checks.txt
    python3 code/01_exposure.py --abilities inputs/onet30_1/Abilities.txt --matrix inputs/aioe/AIOE_DataAppendix.xlsx --out out/scores_onet30_1.csv

The last command makes the scores file `out/scores_*.csv`. It is not kept here, because it is derived from a file that states no licence.
The steps that need the postings are in `improved/README.md`.
