# Code for "2026 Global AI Jobs Barometer" (PwC)

Code written on 22 December 2026 from PwC's documents by an Opus 5.6 agent of the AI-economy census. PwC published no
code and no data. The code cannot reproduce the report here: it needs Lightcast's job postings, which are sold under
licence. See [`../IMPROVEMENT-REPORT.md`](../IMPROVEMENT-REPORT.md).

## Scripts (code/)

- `01_exposure.py`: AI exposure of occupations, the five steps of the methodology appendix. Runs on public files.
- `02_counts.py`: postings to counts by occupation, year, entry level or experienced, and skill. Reads in chunks.
- `03_seniorised.py`: quartiles, new and traditionally senior skills, growth of seniorised and other roles (report,
  page 13), new skills per occupation (findings deck, page 20).
- `04_printed_checks.py`: arithmetic on numbers PwC prints. Needs no postings. Writes `out/checks.txt`.
- `io_util.py`: helpers.

## How to run

From this folder, with the public files in `inputs/` (where to get them: top `README.md`; the scripts stop with a message
when an input is absent). Without the postings:

    python3 test/run_test.py
    python3 code/04_printed_checks.py --out out/checks.txt
    python3 code/01_exposure.py --abilities inputs/onet30_1/Abilities.txt --matrix inputs/aioe/AIOE_DataAppendix.xlsx --out out/scores_onet30_1.csv --compare inputs/aioe/AIOE_DataAppendix.xlsx --report out/exposure_check_onet30_1.txt

The same with `onet24_2` in place of `onet30_1` checks the exposure step against the published scores. The files
`out/scores_*.csv` are not in the repository (derived from a file that states no licence): the `01_exposure.py` command makes them.

With the postings, in the layout of `out/layout.md`:

    python3 code/02_counts.py --postings postings.csv --out-postings n.csv --out-skills m.csv
    python3 code/03_seniorised.py --scores out/scores_onet30_1.csv --counts n.csv --skills m.csv --out main.csv --out-quartiles quartiles.csv --out-roles roles.csv

The other readings of "seniorised": `--min-skills 1` (one skill is enough), or `--unit posting --postings postings.csv`.

Run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4, openpyxl. `04_printed_checks.py --report` and `--us` (the PDFs of the
full report and of the US edition, to read two charts again) also need PyMuPDF and those PDFs, which are PwC's and not kept here.

## Switches

- 01: `--average pooled|scores|abilities`, `--compare`, `--report`.
- 02: `--base`, `--end`, `--country`, `--max-entry`, `--missing drop|senior`, `--sep`, `--chunk`.
- 03: `--unit occupation|posting`, `--min-skills`, `--cut scored|posted`, `--new-min`, `--old-max`, `--senior-min`.

Every choice PwC's documents do not settle is in `out/choices.tsv`.

## Data

- `inputs/onet*/Abilities.txt`: public, in the text files of the O*NET database (https://www.onetcenter.org/db_releases.html), CC BY 4.0.
- `inputs/aioe/AIOE_DataAppendix.xlsx`: public, https://github.com/AIOE-Data/AIOE (Felten, Raj and Seamans, 2021).
- The postings: Lightcast, under licence.
- PwC's own ability matrix and scores: not published.

## Test

`test/run_test.py` makes tiny made-up files in a temporary folder, runs the scripts, writes only "passed" or "failed" to
`test/RESULT.txt`, and deletes the files. No number from them is a result.
