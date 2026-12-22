"""Execution test on tiny made-up files. Writes only "passed" or "failed" to test/RESULT.txt.
The made-up files live in a temporary folder that is deleted; no number from them is printed or kept.
Usage: python3 test/run_test.py
"""
import os
import subprocess
import sys
import tempfile
from collections import defaultdict
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "..", "code")
MARK = "MADE UP, FOR EXECUTION ONLY\n"
RES = []


def check(name, ok):
    RES.append(f"{name}: {'passed' if ok else 'failed'}")


def run(script, *args):
    r = subprocess.run([sys.executable, os.path.join(CODE, script), *map(str, args)], capture_output=True, text=True)
    return r.returncode == 0, r.stdout


def save(df, path):
    with open(path, "w") as f:
        f.write(MARK)
        df.to_csv(f, index=False)


def made_up(rng):
    """16 occupations, 4 per quartile. In the top quartile two occupations get 14 new senior skills and grow by a planted
    rate, one gets 3 such skills, one gets new skills that are not senior."""
    occs = [f"{11 + i}-{1000 + i}" for i in range(16)]
    score = pd.DataFrame({"occ": occs, "score": np.linspace(0, 1, 16)})
    entry = {o: (200, 180) for o in occs}
    entry[occs[15]], entry[occs[14]] = (200, 300), (100, 150)      # planted growth of the seniorised group
    entry[occs[13]], entry[occs[12]] = (200, 160), (200, 160)      # planted growth of the other group
    P = []

    def post(o, y, yrs, sk, country="US"):
        P.append([y, country, o, yrs, sk])
    for o in occs:
        for y, n in zip((2019, 2025), entry[o]):
            for _ in range(n):
                post(o, y, int(rng.integers(0, 3)), [f"common{j}" for j in rng.integers(0, 6, 3)])
        for y in (2019, 2025):
            for _ in range(80):
                post(o, y, int(rng.integers(3, 12)), [f"common{j}" for j in rng.integers(0, 6, 2)])

    def sprinkle(o, y, senior, skill, times):
        rows = [r for r in P if r[0] == y and r[2] == o and (r[3] > 2) == senior and r[1] == "US"]
        for j in rng.choice(len(rows), times, replace=False):
            rows[j][4].append(skill)
    for j in range(14):
        for o in occs[14:]:
            sprinkle(o, 2019, True, f"lead{j}", 30)                # 60 in the quartile: more than 50
            sprinkle(o, 2025, False, f"lead{j}", 20)
        sprinkle(occs[15], 2019, False, f"lead{j}", 2)
    for j in range(3):
        sprinkle(occs[13], 2025, False, f"lead{j}", 15)
    sprinkle(occs[13], 2025, False, "lead9", 10)                   # 10 mentions: not new
    for j in range(14):
        sprinkle(occs[12], 2025, False, f"tool{j}", 15)            # new, never senior
        sprinkle(occs[12], 2019, True, f"tool{j}", 50)             # exactly 50: not enough
        sprinkle(occs[2], 2025, False, f"lead{j}", 15)             # new in the bottom quartile, senior only in the top one
    for o in (occs[13], occs[12]):                                 # 6 mentions in the quartile in 2019: not senior
        sprinkle(o, 2019, False, "seen", 3)
    sprinkle(occs[15], 2019, True, "seen", 60)
    sprinkle(occs[15], 2025, False, "seen", 30)
    for _ in range(40):
        post(occs[15], 2025, np.nan, ["lead0"])
        post(occs[15], 2025, 1, ["lead0"], "UK")
        post(occs[15], 2022, 1, ["lead0"])
        post("99-9999", 2025, 1, ["lead0"])
    df = pd.DataFrame(P, columns=["year", "country", "occ", "min_years", "skills"])
    df["skills"] = ["|".join(s) for s in df.skills]
    df.insert(0, "posting_id", [f"p{i}" for i in range(len(df))])
    return score, df.sample(frac=1, random_state=1), occs


def reference(score, df, occs, unit, k, missing="drop"):
    """The same table by loops over single postings, written apart from the scripts."""
    order = sorted(occs, key=lambda o: float(score[score.occ == o].score.iloc[0]))
    quart = {o: i * 4 // len(order) + 1 for i, o in enumerate(order)}
    men, sen_q, ent_q, rows = defaultdict(int), defaultdict(int), defaultdict(int), []
    for r in df.itertuples():
        if r.country != "US" or r.year not in (2019, 2025) or r.occ not in quart:
            continue
        if r.min_years != r.min_years:
            if missing == "drop":
                continue
            senior = True
        else:
            senior = r.min_years > 2
        sk = set(r.skills.split("|"))
        rows.append((r.year, r.occ, senior, sk))
        for s in sk:
            if not senior:
                men[r.occ, r.year, s] += 1
            if r.year == 2019:
                (sen_q if senior else ent_q)[quart[r.occ], s] += 1
    allsk = {s for x in rows for s in x[3]}
    new = {(o, s) for o in quart for s in allsk if men[o, 2025, s] > 10 and men[o, 2019, s] <= 5}
    both = {(o, s) for o, s in new if sen_q[quart[o], s] > 50 and ent_q[quart[o], s] <= 5}
    count = {"seniorised": {2019: 0, 2025: 0}, "other": {2019: 0, 2025: 0}}
    for y, o, senior, sk in rows:
        if senior or quart[o] != 4:
            continue
        n = sum((o, s) in both for s in (sk if unit == "posting" else allsk))
        count["seniorised" if n >= k else "other"][y] += 1
    per = {z: sum(quart[o] == z for o, s in new) / sum(v == z for v in quart.values()) for z in (1, 2, 3, 4)}
    share = {}
    for z in (1, 2, 3, 4):
        u = {s for o, s in new if quart[o] == z}
        share[z] = 100 * sum(sen_q[z, s] > 50 and ent_q[z, s] <= 5 for s in u) / len(u) if u else np.nan
    return count, per, share


def same(path, count):
    t = pd.read_csv(path, index_col=0)
    return all(t.loc[g, f"postings_{y}"] == count[g][y] for g in count for y in (2019, 2025))


def main():
    rng = np.random.default_rng(3)
    score, df, occs = made_up(rng)
    with tempfile.TemporaryDirectory() as d:
        f = lambda n: os.path.join(d, n)
        score.to_csv(f("s.csv"), index=False)
        save(df, f("p.csv"))
        ok, _ = run("02_counts.py", "--postings", f("p.csv"), "--out-postings", f("n.csv"), "--out-skills", f("m.csv"))
        check("02_counts.py finishes", ok)
        ok, _ = run("02_counts.py", "--postings", f("p.csv"), "--out-postings", f("n2.csv"), "--out-skills", f("m2.csv"), "--chunk", 97)
        check("small chunks give the same counts", ok and open(f("n.csv")).read() == open(f("n2.csv")).read()
              and open(f("m.csv")).read() == open(f("m2.csv")).read())
        hand = defaultdict(int)
        for r in df[(df.country == "US") & df.year.isin([2019, 2025]) & df.min_years.notna()].itertuples():
            for s in set(r.skills.split("|")):
                hand[r.occ, r.year, "senior" if r.min_years > 2 else "entry", s] += 1
        m = pd.read_csv(f("m.csv")).set_index(["occ", "year", "level", "skill"]).mentions
        check("mentions equal a count by hand, a skill once per posting", m.to_dict() == dict(hand))
        base = ["--scores", f("s.csv"), "--counts", f("n.csv"), "--skills", f("m.csv")]
        ok, _ = run("03_seniorised.py", *base, "--out", f("a.csv"), "--out-quartiles", f("q.csv"), "--out-roles", f("r.csv"))
        check("03_seniorised.py finishes", ok)
        c, per, share = reference(score, df, occs, "occupation", 11)
        check("postings of both groups and years equal a second calculation posting by posting", same(f("a.csv"), c))
        t = pd.read_csv(f("a.csv"), index_col=0)
        check("planted growth of the seniorised group recovered", abs(t.change_percent["seniorised"] - 50) < 1e-9)
        check("planted growth of the other group recovered", abs(t.change_percent["other"] + 20) < 1e-9)
        q = pd.read_csv(f("q.csv"), index_col=0)
        check("new skills per occupation equal the second calculation", all(abs(q.new_skills_per_occupation[z] - per[z]) < 1e-9 for z in per))
        check("share of new skills that are senior equals the second calculation",
              all(abs(q.percent_unique_new_skills_senior[z] - share[z]) < 1e-9 for z in share if share[z] == share[z]))
        r = pd.read_csv(f("r.csv"), index_col=0)
        check("the planted occupations, and no other, are seniorised", set(r.index[r.seniorised]) == set(occs[14:]))
        ok, _ = run("03_seniorised.py", *base, "--out", f("b.csv"), "--min-skills", 1)
        check("switch --min-skills 1 (the note's rule) equals the second calculation",
              ok and same(f("b.csv"), reference(score, df, occs, "occupation", 1)[0]) and not same(f("b.csv"), c))
        ok, _ = run("03_seniorised.py", *base, "--out", f("c.csv"), "--unit", "posting", "--postings", f("p.csv"), "--chunk", 101)
        check("switch --unit posting equals the second calculation", ok and same(f("c.csv"), reference(score, df, occs, "posting", 1)[0]))
        ok, _ = run("03_seniorised.py", *base, "--out", f("c2.csv"), "--unit", "posting", "--postings", f("p.csv"), "--min-skills", 2)
        check("switch --unit posting --min-skills 2 equals the second calculation", ok and same(f("c2.csv"), reference(score, df, occs, "posting", 2)[0]))
        ok, _ = run("02_counts.py", "--postings", f("p.csv"), "--out-postings", f("n3.csv"), "--out-skills", f("m3.csv"), "--missing", "senior")
        ok2, _ = run("03_seniorised.py", "--scores", f("s.csv"), "--counts", f("n3.csv"), "--skills", f("m3.csv"), "--out", f("d.csv"))
        check("switch --missing senior equals the second calculation", ok and ok2 and same(f("d.csv"), reference(score, df, occs, "occupation", 11, "senior")[0]))
        extra = pd.concat([score, pd.DataFrame({"occ": [f"90-{i}" for i in range(16)], "score": np.linspace(2, 3, 16)})])
        extra.to_csv(f("s2.csv"), index=False)
        ok, _ = run("03_seniorised.py", "--scores", f("s2.csv"), *base[2:], "--out", f("e.csv"), "--cut", "posted")
        check("switch --cut posted ignores occupations with no posting", ok and same(f("e.csv"), c))
        score.assign(occ=[str(i) for i in range(16)]).to_csv(f("s3.csv"), index=False)
        ok, _ = run("03_seniorised.py", "--scores", f("s3.csv"), *base[2:], "--out", f("g.csv"))
        check("03 stops when the occupation codes of the two files differ", not ok)

        # added by the second check: rows without a posting id, a year the counts do not hold, what is left out
        blank = df.assign(posting_id=np.nan)
        save(blank, f("p4.csv"))
        ok, said = run("02_counts.py", "--postings", f("p4.csv"), "--out-postings", f("n4.csv"), "--out-skills", f("m4.csv"))
        ok2, _ = run("02_counts.py", "--postings", f("p4.csv"), "--out-postings", f("n5.csv"), "--out-skills", f("m5.csv"), "--chunk", 97)
        check("postings with no id are counted one by one, whatever the chunk", ok and ok2 and open(f("m.csv")).read()
              == open(f("m4.csv")).read() == open(f("m5.csv")).read())
        ok, _ = run("03_seniorised.py", *base[:2], "--counts", f("n4.csv"), "--skills", f("m4.csv"), "--out", f("h.csv"), "--unit", "posting", "--postings", f("p4.csv"))
        check("switch --unit posting works with no posting id", ok and same(f("h.csv"), reference(score, df, occs, "posting", 1)[0]))
        used = df[(df.country == "US") & (df.year == 2025)]
        check("02 says how many postings it leaves out", f"2025: {len(used)} postings with an occupation code, {used.min_years.isna().sum()} left out" in said)
        ok, said = run("03_seniorised.py", *base, "--out", f("i.csv"))
        lost = df[(df.occ == "99-9999") & (df.year == 2025) & (df.min_years <= 2)]
        check("03 says how many postings have no exposure score", ok and f"left out: 1 occupations with no exposure score, entry-level postings 0 in 2019, {len(lost)} in 2025" in said)
        ok, _ = run("03_seniorised.py", *base, "--out", f("j.csv"), "--base", 2018)
        check("03 stops when the counts do not hold a year asked for", not ok)

        # exposure step: two occupations, 52 abilities, by hand
        names = [f"ability {i}" for i in range(52)]
        mat = pd.DataFrame(rng.random((52, 10)), index=names)
        mat.to_csv(f("x.csv"))
        rows, hand = [], {}
        for o in ("11-1011.00", "11-1011.03", "23-1011.00", "35-1011.00"):
            num = den = 0
            for nme in names:
                im, lv = float(rng.uniform(1, 5)), float(rng.uniform(0, 7))
                rows += [(o, nme, "IM", im), (o, nme, "LV", lv)]
                num += im * lv * mat.loc[nme].sum()
                den += im * lv
            hand.setdefault(o[:7], []).append((num, den))
        pd.DataFrame(rows, columns=["O*NET-SOC Code", "Element Name", "Scale ID", "Data Value"]).to_csv(f("ab.txt"), sep="\t", index=False)
        ok, _ = run("01_exposure.py", "--abilities", f("ab.txt"), "--matrix", f("x.csv"), "--out", f("o.csv"))
        o = pd.read_csv(f("o.csv"), index_col=0)
        pooled = pd.Series({k: sum(x for x, _ in v) / sum(y for _, y in v) for k, v in hand.items()})
        means = pd.Series({k: np.mean([x / y for x, y in v]) for k, v in hand.items()})
        check("01_exposure.py equals a calculation by hand, O*NET codes pooled", ok and np.allclose(o.raw[pooled.index], pooled))
        ok2, _ = run("01_exposure.py", "--abilities", f("ab.txt"), "--matrix", f("x.csv"), "--out", f("o2.csv"), "--average", "scores")
        o2 = pd.read_csv(f("o2.csv"), index_col=0)
        check("switch --average scores equals a calculation by hand", ok2 and np.allclose(o2.raw[means.index], means) and not np.allclose(means, pooled))
        check("scores run from 0 to 1", ok and o.score.min() == 0 and o.score.max() == 1)
    text = "Execution test on made-up files. Only passed or failed is recorded.\n" + "\n".join(RES) + "\n"
    open(os.path.join(HERE, "RESULT.txt"), "w").write(text)
    print(text)
    sys.exit(any(r.endswith("failed") for r in RES))


if __name__ == "__main__":
    main()
