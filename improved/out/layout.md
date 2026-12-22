# Input files the code expects

The postings are Lightcast's and are sold under licence. Column names are ours.

## postings.csv (one row per posting, duplicates already removed)

| column | type | meaning |
|---|---|---|
| posting_id | text | the posting (each row counts as one posting, whatever its id) |
| year | whole number | year of the posting, one per posting |
| country | text | `US` for the main output |
| occ | text | occupation code, the same codes as in the scores file (six-digit SOC, for example 23-1011). A posting with no code is left out |
| min_years | number or empty | years of experience asked for (the lower figure when a range is given) |
| skills | text | the skill tags of the posting, separated by a vertical bar |

## scores.csv (made by `01_exposure.py`, or any other file with these columns)

| column | type | meaning |
|---|---|---|
| occ | text | occupation code |
| score | number | AI exposure |

## Matrix of abilities by applications (for `01_exposure.py`)

A CSV with the 52 O*NET abilities as rows and the AI applications as columns, or the AIOE data appendix (xlsx).

## Numbers to expect with PwC's data

| number | value | where |
|---|---|---|
| growth of seniorised roles, top quartile, 2019 to 2025 | 35 percent | report, page 13 |
| growth of other roles | -10 percent | report, page 13 |
| new skills per occupation, lowest to highest exposure | 144, 166, 187, 207 | findings deck, page 20 |
| new skills that are traditionally senior, lowest and highest quartile | 7 and 52 percent | findings deck, page 20 |
| US entry-level jobs analysed | 2.4 million | press release |
