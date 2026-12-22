"""AI occupational exposure (AIOE), the five steps of the methodology appendix, page 6.
1 ability profile of each occupation (O*NET importance and level); 2 matrix of 52 abilities by 10 AI applications;
3 exposure of an ability = sum over the applications; 4 score of an occupation = mean of the ability exposures weighted
by importance x level; 5 scale to 0-1.
Several O*NET codes can share a six-digit SOC code: by default their abilities are pooled into one weighted mean.
PwC's refreshed matrix is not published. The public matrix of Felten, Raj and Seamans (2021) has the same layout.
"""
import argparse
import numpy as np
import pandas as pd
from io_util import need_file

RENAME = {"Visual Color Determination": "Visual Color Discrimination"}  # the matrix's name for the O*NET ability


def read_matrix(path):
    m = pd.read_excel(path, sheet_name="Appendix D", index_col=0) if path.endswith("xlsx") else pd.read_csv(path, index_col=0)
    return m.rename(index=RENAME)


def scores(abilities, matrix, average="pooled"):
    exposure = matrix.sum(axis=1)
    a = abilities.pivot_table(index=["O*NET-SOC Code", "Element Name"], columns="Scale ID", values="Data Value").reset_index()
    a["occ"] = a["O*NET-SOC Code"].str[:7]
    unit = "O*NET-SOC Code"
    if average == "abilities":
        a = a.groupby(["occ", "Element Name"])[["IM", "LV"]].mean().reset_index()
        unit = "occ"
    a["e"] = a["Element Name"].map(exposure)
    if a.e.isna().any():
        raise SystemExit(f"abilities not in the matrix: {sorted(a[a.e.isna()]['Element Name'].unique())}")
    a["w"] = a.IM * a.LV
    if average == "pooled":
        unit = "occ"
    raw = (a.w * a.e).groupby(a[unit]).sum() / a.w.groupby(a[unit]).sum()
    raw = raw.groupby(raw.index.str[:7]).mean()
    out = pd.DataFrame({"raw": raw, "score": (raw - raw.min()) / (raw.max() - raw.min())})
    out.index.name = "occ"
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--abilities", required=True, help="O*NET Abilities.txt")
    p.add_argument("--matrix", required=True, help="abilities by applications: CSV, or the AIOE data appendix (xlsx)")
    p.add_argument("--out", required=True)
    p.add_argument("--average", choices=["pooled", "scores", "abilities"], default="pooled",
                   help="O*NET codes in one SOC code: one weighted mean over all; mean of their scores; scores of their mean abilities")
    p.add_argument("--compare", help="the AIOE data appendix: compare with its published scores")
    p.add_argument("--report", help="write the comparison to this file")
    a = p.parse_args()
    need_file(a.abilities, "the file Abilities.txt of the O*NET database (https://www.onetcenter.org/db_releases.html, text files), public.")
    need_file(a.matrix, "the AIOE data appendix AIOE_DataAppendix.xlsx (https://github.com/AIOE-Data/AIOE), public, or a CSV of abilities by applications.")
    if a.compare:
        need_file(a.compare, "the AIOE data appendix AIOE_DataAppendix.xlsx (https://github.com/AIOE-Data/AIOE), public.")
    ab = pd.read_csv(a.abilities, sep="\t")
    s = scores(ab, read_matrix(a.matrix), a.average)
    s.to_csv(a.out)
    lines = [f"{len(s)} occupations scored"]
    if "23-1011" in s.index:
        lines.append(f"Lawyers: raw {s.raw['23-1011']:.2f}, scaled {s.score['23-1011']:.3f} (PwC prints 6.85 and 0.974 with its own matrix)")
    if a.compare:
        pub = pd.read_excel(a.compare, sheet_name="Appendix A").set_index("SOC Code")["AIOE"]
        c = s.index.intersection(pub.index)
        z = (s.raw[c] - s.raw[c].mean()) / s.raw[c].std()
        code = ab["O*NET-SOC Code"].drop_duplicates()
        one = pd.Series(code.groupby(code.str[:7]).size().reindex(c) == 1)
        same = (z.rank(pct=True) > .75) == (pub[c].rank(pct=True) > .75)
        lines += [f"{len(c)} of the {len(pub)} published occupations found",
                  f"correlation with the published scores {np.corrcoef(s.raw[c], pub[c])[0, 1]:.5f}",
                  f"largest difference {(z - pub[c]).abs().max():.3f} standard deviations, median {(z - pub[c]).abs().median():.4f}",
                  f"largest difference, {int(one.sum())} occupations with one O*NET code {(z - pub[c]).abs()[one].max():.3f}, "
                  f"{int((~one).sum())} with several {(z - pub[c]).abs()[~one].max():.3f}",
                  f"same side of the top-quartile cut: {int(same.sum())} of {len(c)}"]
    text = "\n".join(lines)
    print(text)
    if a.report:
        open(a.report, "w").write(text + "\n")


if __name__ == "__main__":
    main()
