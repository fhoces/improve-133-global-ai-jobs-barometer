"""Arithmetic on numbers printed in PwC's documents, to test how its rules can be read. Needs no postings.
With --report (the PDF of the full report) and --us (the US edition) the two charts are read again from the drawings.
"""
import argparse
import math
import os

# US edition, page 9: postings by AI exposure quartile, millions, lowest exposure first
Q2024, Q2025 = [4.1, 8.0, 11.6, 12.7], [4.6, 9.2, 13.4, 13.7]
UP, DOWN = .35, -.10                                   # report, page 13
NEW_PER_OCC = [144, 166, 187, 207]                     # findings deck, page 20
SENIOR_TOP, SENIOR_BOTTOM = 52, 7                      # findings deck, page 20
ENTRY_POSTINGS = 2.4e6                                 # press release: entry-level jobs analysed in the US
TOP2019, TOP2025 = 2.149, 2.243                        # report, page 12: read off the drawn line of the top quartile
US2019, US2025 = 2.001, 1.901                          # US edition, page 8: the same for all US postings of the top quartile
SKILLS = 34000                                         # Lightcast's skill list, lightcast.io/taxonomies/skills-taxonomy, 2026-12-22


def need_pdf(pdf, what):
    if not os.path.isfile(pdf):
        raise SystemExit(f"input missing: {pdf}\nThis is {what}, a PDF of PwC (all rights reserved), not kept here. See 'Where to get the original materials' of the top README.md.")
    try:
        import fitz
    except ImportError:
        raise SystemExit("PyMuPDF is needed to read a PDF: pip install pymupdf")
    return fitz


def read_chart(pdf):
    fitz = need_pdf(pdf, "the full report")
    page = fitz.open(pdf)[11]
    label = {w[4]: (w[1] + w[3]) / 2 for w in page.get_text("words") if w[4] in ("9.0", "0.0") and w[0] < 200}
    unit = (label["0.0"] - label["9.0"]) / 9
    for d in page.get_drawings():
        r, g, b = d["color"] or (0, 0, 0)
        if len(d["items"]) == 13 and r > .9 and g < .5:           # the darkest orange line: top quartile, 2012 to 2025
            y = [d["items"][0][1].y] + [i[2].y for i in d["items"]]
            v = [1 + (y[0] - x) / unit for x in y]                # every line starts at 1 in 2012
            return round(v[7], 3), round(v[13], 3)
    raise SystemExit("line not found")


def read_us(pdf):
    fitz = need_pdf(pdf, "the US edition of the report")
    page = fitz.open(pdf)[7]
    label = {w[4]: (w[1] + w[3]) / 2 for w in page.get_text("words") if w[4] in ("7%", "0%")}   # the axis prints 7 as "7%"
    unit = (label["0%"] - label["7%"]) / 7
    lines = [{round(q.x): q.y for i in d["items"] for q in i[1:] if hasattr(q, "x")} for d in page.get_drawings()
             if d["color"] and len(d["items"]) > 8]
    top = max(lines, key=lambda s: s[max(s)])                 # the lowest line at the right end: top quartile
    x0, x1 = min(top), max(top)
    y = {2012 + round(13 * (x - x0) / (x1 - x0)): v for x, v in top.items()}
    return [round(1 + (y[2012] - y[t]) / unit, 3) for t in (2019, 2024, 2025)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--report")
    p.add_argument("--us")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    L = ["Checks by arithmetic on printed numbers. The main output (report, page 13) was not run: the postings are not public.", ""]
    L.append("1. The quartiles do not hold equal numbers of postings")
    for y, q in ((2024, Q2024), (2025, Q2025)):
        L.append(f"US postings by quartile, {y}: " + ", ".join(f"{100 * x / sum(q):.0f}" for x in q) + " percent. A cut over these postings would give 25 each.")
    L.append("This fits quartiles cut over occupations, each counted once.")
    L += ["", "2. Ratios on page 20 of the deck",
          f"207 / 144 = {207 / 144:.2f}, printed 1.4: {'agrees' if round(207 / 144, 1) == 1.4 else 'differs'}",
          f"52 / 7 = {52 / 7:.1f}, printed 7: {'agrees' if math.floor(52 / 7) == 7 else 'differs'}"]
    L += ["", "3. Mentions of a new skill cannot grow by 35 percent",
          f"More than 10 mentions in 2025 and 5 or fewer in 2019: at least 11 / 5 - 1 = +{100 * (11 / 5 - 1):.0f} percent per skill.",
          "So the 35 percent is not a growth of skill mentions. It counts postings."]
    v19, v25 = read_chart(a.report) if a.report else (TOP2019, TOP2025)
    u19, u25 = US2019, US2025
    if a.us:
        u19, u24, u25 = read_us(a.us)
        print(f"US chart read again: 2025 over 2024 is {u25 / u24:.2f}; page 9 prints 13.7 / 12.7 = {13.7 / 12.7:.2f}")
    growth = {"four": v25 / v19 - 1, "US": u25 / u19 - 1}
    share = {k: (g - DOWN) / (UP - DOWN) for k, g in growth.items()}
    L += ["", "4. Share of seniorised roles in 2019",
          "Growth of US entry-level postings in the top quartile is not printed. Two drawn lines stand near it, 2019 to 2025:",
          f"  entry-level postings, four countries, the US about 73 percent of their postings (report, page 12): {100 * growth['four']:+.0f} percent",
          f"  all US postings, entry-level or not (US edition, page 8): {100 * growth['US']:+.0f} percent",
          f"With +35 and -10 percent for the two groups, seniorised roles were {100 * share['four']:.0f} or {100 * share['US']:.0f} percent of these postings in 2019."]
    cap = SKILLS * SENIOR_TOP / 100
    L += ["", "5. An occupation or a single posting",
          "A traditionally senior skill has 5 or fewer mentions in all entry-level postings of the quartile in 2019. So the postings of",
          "2019 that hold one are at most 5 times the number of such skills. Lightcast's skill list has about 34,000 skills",
          "(lightcast.io/taxonomies/skills-taxonomy, read 2026-12-22), and 52 percent of the new skills of the top quartile are",
          f"traditionally senior (deck, page 20). So at most about {round(cap, -2):,.0f} skills can count.",
          "Different skills needed if single postings were classified, and the 2.4 million US entry-level jobs of the press release are",
          "those of 2019 and 2025 together:"]
    for name, part in (("in the top quartile alone", 1), ("in all four quartiles, a quarter of them in the top one", 1 / 4)):
        need = {k: share[k] * part * ENTRY_POSTINGS / (2 + growth[k]) / 5 for k in share}
        L.append(f"  {name}: {round(need['four'], -3):,.0f} or {round(need['US'], -3):,.0f} (first or second growth of part 4): "
                 + " and ".join("too many" if need[k] > cap else "possible" for k in ("four", "US")))
    L += ["Even where it is possible, each skill would need its 5 mentions in 5 postings that hold no other such skill.",
          "A classification of occupations has no such limit: all entry-level postings of a seniorised occupation count, in both years.",
          "This is evidence for the occupation, not proof: one of the four cases allows single postings."]
    text = "\n".join(L)
    print(text)
    open(a.out, "w").write(text + "\n")


if __name__ == "__main__":
    main()
