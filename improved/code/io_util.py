"""Read a CSV; a first line starting with "MADE UP" (the mark of the test files) is skipped."""
import os
import pandas as pd


def need_file(path, what):
    """Stop with a clear message when an input file is absent. what: what the file is and where to get it."""
    if not path or not os.path.isfile(path):
        raise SystemExit(f"input missing: {path}\nThis is {what}\nSee the section 'Where to get the original materials' of the top README.md.")


POSTINGS = "the job postings file (Lightcast, sold under licence), in the layout of out/layout.md. It is not public."


def read_input(path, **kw):
    with open(path) as f:
        first = f.readline()
    return pd.read_csv(path, skiprows=1 if first.startswith("MADE UP") else 0, **kw)


def need(df, cols, name):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise SystemExit(f"{name}: columns missing: {missing}")


def postings(path, years, country, size):
    """Yield chunks of the postings of the two years, with the columns of out/layout.md."""
    need_file(path, POSTINGS)
    cols = ["posting_id", "year", "country", "occ", "min_years", "skills"]
    seen = False
    for c in read_input(path, chunksize=size, dtype={"occ": str, "skills": str, "posting_id": str}):
        need(c, cols, path)
        c = c[c.year.isin(years) & (c.country == country) & c.occ.notna()]
        seen = seen or len(c) > 0
        yield c
    if not seen:
        raise SystemExit(f"no posting of {country} in {years}")


def entry_level(min_years, max_entry, missing):
    """entry: 0 to max_entry years asked for; senior: more; None: no years stated (dropped unless missing=senior)."""
    lev = pd.Series(None, index=min_years.index, dtype=object)
    lev[(min_years >= 0) & (min_years <= max_entry)] = "entry"
    lev[min_years > max_entry] = "senior"
    if missing == "senior":
        lev[min_years.isna()] = "senior"
    return lev


def skill_rows(c, sep):
    """One row per posting (row of the file, column "row") and distinct skill."""
    s = c.assign(row=c.index).dropna(subset=["skills"])
    s["skill"] = s.skills.str.split(sep, regex=False)
    s = s.drop(columns="skills").explode("skill")
    s["skill"] = s.skill.str.strip()
    return s[s.skill != ""].drop_duplicates(["row", "skill"])
