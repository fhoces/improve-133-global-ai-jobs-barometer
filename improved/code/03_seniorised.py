"""Seniorised and other entry-level roles in the top quartile of AI exposure: growth of postings (report, page 13),
and new skills per occupation by quartile (findings deck, page 20).

new skill of an occupation: more than 10 mentions in its entry-level postings in the end year, 5 or fewer in the base year.
traditionally senior skill: in the base year, within the quartile, more than 50 mentions in experienced postings and 5 or
fewer in entry-level postings.
--unit occupation (default): an occupation is seniorised when it has at least --min-skills (default 11, "more than 10")
new, traditionally senior skills. All its entry-level postings count, in both years.
--unit posting: a posting is seniorised when it holds at least --min-skills (default 1) of the new, traditionally senior
skills of its occupation, in either year.
"""
import argparse
import pandas as pd
from io_util import need, need_file, postings, entry_level, skill_rows


def quartiles(scores, posted, cut):
    s = scores.dropna(subset=["score"]).set_index("occ").score
    if cut == "posted":
        s = s[s.index.isin(posted)]
    return pd.qcut(s.rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int).rename("quartile")


def flags(skills, q, base, end, new_min, old_max, senior_min):
    """One row per occupation and new skill, with whether the skill is traditionally senior in the occupation's quartile."""
    s = skills.assign(quartile=skills.occ.map(q)).dropna(subset=["quartile"])
    e = s[s.level == "entry"].pivot_table(index=["quartile", "occ", "skill"], columns="year", values="mentions", aggfunc="sum")
    e = e.reindex(columns=[base, end]).fillna(0)
    new = e[(e[end] > new_min) & (e[base] <= old_max)].reset_index()[["quartile", "occ", "skill"]]
    b = s[s.year == base].pivot_table(index=["quartile", "skill"], columns="level", values="mentions", aggfunc="sum")
    b = b.reindex(columns=["entry", "senior"]).fillna(0)
    senior = b[(b.senior > senior_min) & (b.entry <= old_max)].reset_index()[["quartile", "skill"]].assign(senior=True)
    out = new.merge(senior, on=["quartile", "skill"], how="left")
    out["senior"] = out.senior.eq(True)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--scores", required=True, help="columns occ, score")
    p.add_argument("--counts", required=True, help="from 02_counts.py")
    p.add_argument("--skills", required=True, help="from 02_counts.py")
    p.add_argument("--out", required=True)
    p.add_argument("--out-quartiles")
    p.add_argument("--out-roles")
    p.add_argument("--base", type=int, default=2019)
    p.add_argument("--end", type=int, default=2025)
    p.add_argument("--unit", choices=["occupation", "posting"], default="occupation")
    p.add_argument("--min-skills", type=int)
    p.add_argument("--cut", choices=["scored", "posted"], default="scored", help="occupations that set the quartile cuts")
    p.add_argument("--new-min", type=int, default=10)
    p.add_argument("--old-max", type=int, default=5)
    p.add_argument("--senior-min", type=int, default=50)
    p.add_argument("--postings", help="needed for --unit posting")
    p.add_argument("--country", default="US")
    p.add_argument("--max-entry", type=float, default=2)
    p.add_argument("--sep", default="|")
    p.add_argument("--chunk", type=int, default=500000)
    a = p.parse_args()
    k = a.min_skills if a.min_skills is not None else (11 if a.unit == "occupation" else 1)
    need_file(a.scores, "the scores file made by 01_exposure.py (columns occ, score), or any file with these columns.")
    need_file(a.counts, "the counts file made by 02_counts.py from the postings.")
    need_file(a.skills, "the skill counts file made by 02_counts.py from the postings.")
    scores, n, m = (pd.read_csv(f, dtype={"occ": str}) for f in (a.scores, a.counts, a.skills))
    need(scores, ["occ", "score"], a.scores)
    lost = {a.base, a.end} - set(n.year)
    if lost:
        raise SystemExit(f"{a.counts} holds no postings of {sorted(lost)}: use the years given to 02_counts.py")
    n = n[n.level == "entry"].pivot_table(index="occ", columns="year", values="postings", aggfunc="sum")
    n = n.reindex(columns=[a.base, a.end]).fillna(0)
    q = quartiles(scores, n.index, a.cut)
    out = n[~n.index.isin(q.index)]
    if len(out):
        print(f"left out: {len(out)} occupations with no exposure score, entry-level postings "
              + ", ".join(f"{int(out[y].sum())} in {y}" for y in (a.base, a.end)))
    n = n[n.index.isin(q.index)]
    if not len(n):
        raise SystemExit("no occupation of the postings has a score: check that both files use the same codes")
    f = flags(m, q, a.base, a.end, a.new_min, a.old_max, a.senior_min)

    top = n[q.reindex(n.index) == 4]
    sen = f[(f.quartile == 4) & f.senior]
    roles = top.assign(new_senior_skills=sen.groupby("occ").size().reindex(top.index).fillna(0).astype(int))
    if a.unit == "occupation":
        roles["seniorised"] = roles.new_senior_skills >= k
        g = roles.groupby("seniorised")[[a.base, a.end]].sum().reindex([True, False]).fillna(0)
    else:
        if not a.postings:
            raise SystemExit("--unit posting needs --postings")
        pairs = pd.MultiIndex.from_frame(sen[["occ", "skill"]])
        hit = pd.Series(0, index=[a.base, a.end])
        for c in postings(a.postings, [a.base, a.end], a.country, a.chunk):
            c = c[(entry_level(c.min_years, a.max_entry, "drop") == "entry") & c.occ.isin(top.index)]
            s = skill_rows(c, a.sep)
            s = s[pd.MultiIndex.from_frame(s[["occ", "skill"]]).isin(pairs)]
            w = s.groupby(["year", "row"]).size()
            hit = hit.add(w[w >= k].groupby("year").size(), fill_value=0)
        g = pd.DataFrame([hit, top.sum() - hit], index=[True, False])[[a.base, a.end]]
    g.index = ["seniorised", "other"]
    g.loc["all"] = g.sum()
    g.columns = [f"postings_{a.base}", f"postings_{a.end}"]
    g["change_percent"] = 100 * (g.iloc[:, 1] / g.iloc[:, 0].where(g.iloc[:, 0] > 0) - 1)
    g.index.name = "roles"
    g.to_csv(a.out)
    if a.out_roles:
        roles.to_csv(a.out_roles)
    if a.out_quartiles:
        occs = q.reindex(n.index)
        t = pd.DataFrame({"occupations": occs.groupby(occs).size(), "new_skills": f.groupby("quartile").size()}).fillna(0)
        t["new_skills_per_occupation"] = t.new_skills / t.occupations
        u = f.drop_duplicates(["quartile", "skill"])
        t["percent_unique_new_skills_senior"] = 100 * u.groupby("quartile").senior.mean()
        t.index = t.index.astype(int)
        t.index.name = "quartile"
        t.to_csv(a.out_quartiles)


if __name__ == "__main__":
    main()
