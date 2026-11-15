"""Consistency checks on the Source Data cells reproduced by replay.py (Fig. 1f and Fig. 2g).
Reads only the transcribed CSVs (PMC9477734-*.csv) and, for check 2, replay.py's randn.
Run:  python checks.py     (needs numpy and scipy)
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

from replay import BLOCKS, matlab_randn

HERE = Path(__file__).resolve().parent


def load():
    cols = {}
    for r in csv.DictReader(open(HERE / "PMC9477734-pearson-coefficients.csv", encoding="utf-8")):
        cols.setdefault((r["panel"], r["column"]), []).append((r["cell"], r["published"]))
    stated = {}
    for r in csv.DictReader(open(HERE / "PMC9477734-stated-statistics.csv", encoding="utf-8")):
        stated[(r["panel"], r["column"], r["statistic"])] = r["published"]
    return cols, stated


cols, stated = load()


def vals(panel, col):
    return np.array([float(t) for _, t in cols[(panel, col)]])


def decimals(text):
    return len(text.split(".")[1]) if "." in text else 0


print("1. Where the values sit in the stream (draw numbers start at 0; 'gap' = draws between blocks)")
end = None
for sheet, panel, col, off, n, a, b in BLOCKS:
    gap = "" if end is None else f"  gap of {off - end} draw(s) after the previous block"
    print(f"   {panel} {col:7s} draws {off}-{off + n - 1}  n={n:2d}  value = {a:.2f} + {b:.2f}*randn{gap}")
    end = off + n
print("   Fig. 1f blocks (0h..96h) are consecutive: draws 253-361 (109 draws, no gap); draws 0-252 before them and")
print("   362-435 between Fig. 1f and Fig. 2g (74 draws) are not found in any published column of these workbooks.")

print("\n2. Free least-squares fit of each published column to its window (no rounding of a, b assumed)")
z = matlab_randn(462)
for sheet, panel, col, off, n, a, b in BLOCKS:
    y = vals(panel, col)
    A = np.vstack([np.ones(n), z[off:off + n]]).T
    (fa, fb), *_ = np.linalg.lstsq(A, y, rcond=None)
    print(f"   {panel} {col:7s} fitted a = {fa:.5f}, b = {fb:.5f}   (round values used: {a:.2f}, {b:.2f});"
          f" max |residual| = {np.abs(y - A @ [fa, fb]).max():.1e}")

print("\n3. Printed precision of each column (number of decimals in the stored cell text)")
for (panel, col), cells in cols.items():
    d = [decimals(t) for _, t in cells]
    role = {"1f": "reproduced", "2g": "reproduced" if col == "pom2-8" else "NOT reproduced (WT)",
            "1e": "context: Fig. 1e density", "1i": "context: Fig. 1i curvature", "2i": "context: Fig. 2i curvature"}[panel]
    print(f"   {panel} {col:20s} n={len(d):2d}  max decimals {max(d):2d}, share of cells with <= 4 decimals {np.mean(np.array(d) <= 4):.2f}   [{role}]")

print("\n4. Summary statistics typed into the sheets vs recomputed from the cells (95% CI = mean +/- t(0.975, n-1)*SD/sqrt(n))")
for sheet, panel, col, off, n, a, b in BLOCKS:
    y = vals(panel, col)
    h = stats.t.ppf(0.975, n - 1) * y.std(ddof=1) / np.sqrt(n)
    lo, hi = stated[(panel, col, "low 95% CI")], stated[(panel, col, "high 95% CI")]
    dec = max(decimals(lo), decimals(hi))
    unit = 10.0 ** -dec
    err = max(abs(round(y.mean() - h, dec) - float(lo)), abs(round(y.mean() + h, dec) - float(hi)))
    verdict = "match" if err < 1e-9 else ("differs by one unit of the last printed digit" if err < 1.5 * unit else "differs")
    print(f"   {panel} {col:7s} n={n:2d} mean {y.mean():.4f} SD {y.std(ddof=1):.4f}  CI recomputed {y.mean()-h:.3f}-{y.mean()+h:.3f}"
          f"  stated {lo}-{hi}  {verdict}")
wt = vals("2g", "WT")
for col, y in (("WT", wt), ("pom2-8", vals("2g", "pom2-8"))):
    print(f"   2g {col:7s} stated mean {stated[('2g', col, 'Mean')]}, SD {stated[('2g', col, 'SD')]}, N {stated[('2g', col, 'N (foci)')]}"
          f"; recomputed mean {y.mean():.3f}, SD {y.std(ddof=1):.3f}, N {len(y)}")

print("\n5. Sample sizes: Fig. 1f (Pearson) vs Fig. 1e (density) at each time point")
print("   ", {c: (len(cols[('1f', c)]), len(cols[('1e', c)])) for c in ['0h', '24h', '48h', '72h', '96h']})

print("\n6. Stated p-values (Fig. 1f, each time point vs 48 hpd; Fig. 2g, pom2-8 vs WT) vs t tests on the cells")
ref = vals("1f", "48h")
for col in ["0h", "24h", "72h", "96h"]:
    y = vals("1f", col)
    pw = stats.ttest_ind(y, ref, equal_var=False).pvalue
    ps = stats.ttest_ind(y, ref).pvalue
    print(f"   1f {col:4s} vs 48h: stated p {stated[('1f', col, 'p')]!r:10}  Welch p = {pw:.2g}, Student p = {ps:.2g}")
dref = vals("1e", "48h")
y = vals("1e", "72h")
print(f"   (Fig. 1e density, 72h vs 48h, for comparison: stated p 0.2684 in the sheet; Welch p = {stats.ttest_ind(y, dref, equal_var=False).pvalue:.4f},"
      f" Student p = {stats.ttest_ind(y, dref).pvalue:.4f})")
y = vals("2g", "pom2-8")
print(f"   2g pom2-8 vs WT: stated p {stated[('2g', 'pom2-8', 'p')]!r}  Welch p = {stats.ttest_ind(y, wt, equal_var=False).pvalue:.2g}")

print("\n7. The 22 WT cells of Fig. 2 and the 22 WT cells at 48 hpd of Fig. 1")
c1 = vals("1i", "CESA3 (WT, 48 hpd)")
c2 = vals("2i", "WT")
print(f"   CESA3-curvature correlation: Fig. 1i rows 65-86 equal Fig. 2i WT cell by cell: {bool(np.array_equal(c1, c2))}")
s48 = vals("1f", "48h")
r = np.corrcoef(s48, wt)[0, 1]
print(f"   Pearson coefficient of the same cells: Fig. 1f 48h (generated) mean {s48.mean():.4f}, SD {s48.std(ddof=1):.4f};"
      f" Fig. 2g WT mean {wt.mean():.4f}, SD {wt.std(ddof=1):.4f}; row-wise correlation r = {r:.2f} (n = 22)")
print(f"   largest |difference| between the two columns, row by row: {np.abs(s48 - wt).max():.3f}")

print("\n8. Size of the differences (compare.csv, written by replay.py)")
d = [float(r["diff"]) for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))]
print(f"   {len(d)} cells; largest |published - generated| = {max(abs(x) for x in d):.2e} (half the printed step is 5.00e-05)")
