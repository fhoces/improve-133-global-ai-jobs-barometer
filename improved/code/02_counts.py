"""Postings to counts: postings by occupation, year and level; mentions by occupation, year, level and skill.
A skill counts once per posting. Reads the file in chunks, so memory holds only the counts.
Prints how many postings of each year are left out because they state no years of experience.
"""
import argparse
import pandas as pd
from io_util import postings, entry_level, skill_rows


def add(total, part):
    return part if total is None else total.add(part, fill_value=0)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--postings", required=True)
    p.add_argument("--out-postings", required=True)
    p.add_argument("--out-skills", required=True)
    p.add_argument("--base", type=int, default=2019)
    p.add_argument("--end", type=int, default=2025)
    p.add_argument("--country", default="US")
    p.add_argument("--max-entry", type=float, default=2, help="most years of experience of an entry-level posting")
    p.add_argument("--missing", choices=["drop", "senior"], default="drop", help="postings with no years stated")
    p.add_argument("--sep", default="|")
    p.add_argument("--chunk", type=int, default=500000)
    a = p.parse_args()
    n = m = seen = None
    for c in postings(a.postings, [a.base, a.end], a.country, a.chunk):
        if len(c):
            seen = add(seen, c.groupby("year").size())
        c = c.assign(level=entry_level(c.min_years, a.max_entry, a.missing)).dropna(subset=["level"])
        if len(c):
            n = add(n, c.groupby(["occ", "year", "level"]).size())
            m = add(m, skill_rows(c, a.sep).groupby(["occ", "year", "level", "skill"]).size())
    if n is None:
        raise SystemExit("no posting states its years of experience")
    used = n.groupby(level="year").sum().reindex(seen.index).fillna(0)
    for y in seen.index:
        print(f"{y}: {int(seen[y])} postings with an occupation code, {int(seen[y] - used[y])} left out (no years of experience)")
    n.astype(int).rename("postings").to_csv(a.out_postings)
    m.astype(int).rename("mentions").to_csv(a.out_skills)


if __name__ == "__main__":
    main()
