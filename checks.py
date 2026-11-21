"""Consistency checks on the plotted dots of Fig. 7 that need no random-number generator
(except check 5, which tries other seeds). Run extract_figure_points.py and replay.py first.

Needs numpy and scipy. Prints numbered results.
"""
import csv
import glob
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(glob.glob(str(HERE / "*boxplot-dots.csv"))[0], encoding="utf-8")))
cmp_ = [r for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")) if r["diff"] != ""]  # y values claimed
NUC = {"A": "40K", "B": "226Ra", "C": "228Ra"}


def dots(panel, sample):
    return np.array([float(r["value"]) for r in rows if r["panel"] == panel and r["sample"] == sample])


# values printed in the paper (Table 3: soil, n = 20, "AM ± SD"; Table 4: vegetables)
T3 = {"A": (625, 152), "B": (89, 30), "C": (85, 31)}
T4 = {("A", "Cabbage"): (548, 87), ("B", "Cabbage"): (9, 1), ("C", "Cabbage"): (8, 3),
      ("A", "Spinach"): (642, 200), ("B", "Spinach"): (11, 3), ("C", "Spinach"): (12, 3)}
# the "mu = ..." boxes written on Fig. 7 (read off the picture)
MU = {("A", "Soil"): 599, ("A", "Cabbage"): 552, ("A", "Spinach"): 100, ("B", "Soil"): 81,
      ("B", "Cabbage"): 9, ("B", "Spinach"): 11, ("C", "Soil"): 84, ("C", "Cabbage"): 8, ("C", "Spinach"): 12}
F_PRINTED = {"A": 245.3, "B": 156.7, "C": 142.8}

print("1. Fit of the dots of each group to mean + sd * z (the unclipped dots, least squares):")
z = np.random.RandomState(42).standard_normal(200)
START = {("A", "Soil"): 0, ("B", "Soil"): 20, ("C", "Soil"): 40, ("A", "Cabbage"): 60, ("B", "Cabbage"): 75,
         ("C", "Cabbage"): 90, ("B", "Spinach"): 125, ("C", "Spinach"): 145}
for (p, s), st in START.items():
    v = dots(p, s)
    zz = z[st:st + len(v)]
    gen = {int(r["dot"]) - 1 for r in cmp_ if r["panel"] == p and r["sample"] == s and abs(float(r["diff"])) < 0.5}
    idx = sorted(gen)
    b, a = np.polyfit(zz[idx], v[idx], 1)
    print(f"   panel {p} {NUC[p]:>5} {s:<8} draws {st}-{st + len(v) - 1}: mean {a:.4f}, sd {b:.4f} "
          f"({len(idx)} of {len(v)} dots fitted)")

print("\n2. Paper's Tables 3 and 4 'AM ± SD' against the mean and SD of the plotted dots:")
print("   group                     printed AM ± SD    dots mean ± SD (n-1)")
for p in "ABC":
    for s in ("Soil", "Cabbage", "Spinach"):
        v = dots(p, s)
        am, sd = T3[p] if s == "Soil" else T4[(p, s)]
        print(f"   {NUC[p]:>5} {s:<8} n={len(v):<3}     {am:>5} ± {sd:<5}      {v.mean():8.2f} ± {v.std(ddof=1):.2f}")

print("   Table 3 minimum / maximum / median (soil) against the dots:")
for p, (mn, mx, md) in {"A": (326, 964, 609), "B": (35, 198, 86), "C": (22, 179, 90)}.items():
    v = dots(p, "Soil")
    print(f"   {NUC[p]:>5}: printed {mn} / {mx} / {md}; dots {v.min():.1f} / {v.max():.1f} / {np.median(v):.1f}")

print("\n3. The 'mu =' boxes of Fig. 7 against the mean of the plotted dots (rounded):")
ok = 0
for (p, s), mu in MU.items():
    m = dots(p, s).mean()
    ok += round(m) == mu
    print(f"   {NUC[p]:>5} {s:<8} figure mu = {mu:>3}   mean of dots = {m:8.2f}")
print(f"   {ok} of {len(MU)} equal")

print("\n4. Spinach 40K: dots, all 20 =", sorted(set(round(x, 3) for x in dots('A', 'Spinach'))),
      "Bq/kg; the 100 Bq/kg grid line lies at the same height")

print("\n5. Same fit with other seeds (first soil 40K block, draws 0-19, within 0.01 pt):")
v = rows and np.array([float(r["y_pt"]) for r in rows if r["panel"] == "A" and r["sample"] == "Soil"])
hits = []
for seed in range(1000):
    zz = np.random.RandomState(seed).standard_normal(len(v))
    b, a = np.polyfit(zz, v, 1)
    if np.abs(a + b * zz - v).max() < 0.01:
        hits.append(seed)
print(f"   seeds 0-999 that fit: {hits}")

print("\n6. Plotted dots held at a floor (published value = floor; generated value below it):")
for r in cmp_:
    if abs(float(r["diff"])) > 0.5:
        print(f"   panel {r['panel']} {r['radionuclide']} {r['sample']} dot {r['dot']}: plotted {float(r['published']):.3f}, "
              f"generated {float(r['generated']):.3f}")

print("\n7. One-way ANOVA F of the plotted dots (soil, cabbage, spinach) against the F printed on Fig. 7:")
for p in "ABC":
    F = stats.f_oneway(*[dots(p, s) for s in ("Soil", "Cabbage", "Spinach")]).statistic
    print(f"   panel {p} {NUC[p]:>5}: F of dots {F:.1f}, F printed {F_PRINTED[p]}")

print("\n8. Table 3: printed 'AM ± SD' and 'Variance' of the same column:")
for col, (am, sd), var in (("40K", T3["A"], 55254.6), ("226Ra", T3["B"], 784.2), ("228Ra", T3["C"], 843.4)):
    print(f"   {col:>5}: SD {sd}^2 = {sd * sd}, printed variance {var} (sqrt = {np.sqrt(var):.1f})")

print("\n9. Median (solid) and mean (dashed) lines drawn in the boxes of Fig. 7 against the plotted dots:")
import fitz  # PyMuPDF; reads sources/10.1093--jrr--rrag070.pdf

page = fitz.open(str(HERE / "sources" / "10.1093--jrr--rrag070.pdf"))[11]
lines = []
for d in page.get_drawings(extended=True):
    if d.get("type") in ("clip", "group"):
        continue
    r, ops = d["rect"], "".join(i[0] for i in d["items"])
    if d["type"] == "f" and 27 < r.width < 29.5 and r.height < 1.2 and tuple(d["fill"]) in ((0.0, 0.0, 0.0),):
        lines.append(("median" if ops.startswith("lcc") else "mean" if ops.startswith("rere") else None,
                      (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
cal = {}
for p in "ABC":
    r_ = [q for q in rows if q["panel"] == p]
    cal[p] = np.polyfit([float(q["y_pt"]) for q in r_], [float(q["value"]) for q in r_], 1)
gx = {(q["panel"], q["sample"]): float(q["group_x_pt"]) for q in rows}
ok = n = 0
for kind, x, y in sorted(l for l in lines if l[0]):
    (p, s) = min(gx, key=lambda k: abs(gx[k] - x))
    v = np.polyval(cal[p], y)
    g = dots(p, s)
    want = np.median(g) if kind == "median" else g.mean()
    n += 1
    ok += abs(v - want) < 0.01 * abs(cal[p][0]) * 5
    print(f"   panel {p} {NUC[p]:>5} {s:<8} {kind:<6}: line at {v:9.3f}, dots {want:9.3f}")
print(f"   {ok} of {n} lines within 0.05 pt of the median or mean of the plotted dots")

print("\n10. Other plotted dots of the article (pages 10, 11, 13; the scatter plots of Figs. 3-6): best fit of each")
print("    colour group's x and y coordinates (in drawing order) to a window of 1200 normal draws of seed 42:")
doc = fitz.open(str(HERE / "sources" / "10.1093--jrr--rrag070.pdf"))
z12 = np.random.RandomState(42).standard_normal(1200)
for pg in (10, 11, 13):
    groups = {}
    for d in doc[pg - 1].get_drawings(extended=True):
        if d.get("type") in ("clip", "group"):
            continue
        r, ops = d["rect"], "".join(i[0] for i in d["items"])
        if d["type"] in ("f", "fs") and set(ops) == {"c"} and len(ops) in (4, 8) and 1.5 < r.width < 5 \
                and abs(r.width - r.height) < 0.3:
            groups.setdefault(tuple(round(c, 2) for c in d["fill"]), []).append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    for col, pts in groups.items():
        pts = np.array(pts)
        n = len(pts)
        if n < 5:
            continue
        out = []
        for ax in (0, 1):
            best = min(np.abs(np.c_[np.ones(n), z12[s:s + n]] @ np.linalg.lstsq(np.c_[np.ones(n), z12[s:s + n]],
                       pts[:, ax], rcond=None)[0] - pts[:, ax]).max() for s in range(1200 - n))
            out.append(best)
        print(f"    page {pg} colour {col}: {n} dots, smallest max residual x {out[0]:.2f} pt, y {out[1]:.2f} pt (match would be < 0.01)")
