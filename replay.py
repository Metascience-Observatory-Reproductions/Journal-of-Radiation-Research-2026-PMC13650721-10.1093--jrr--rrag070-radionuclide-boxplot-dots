"""Regenerate the plotted dots of Fig. 7 from NumPy's legacy generator, np.random.seed(42).

Paper: "Soil-to-plant transfer and radiological risk assessment of naturally occurring radionuclides
in vegetables from Lay Gayint, Ethiopia", Journal of Radiation Research 67(5), 2026, 837-855.
https://doi.org/10.1093/jrr/rrag070

The values are the heights of the dots in the three box plots of Fig. 7 (activity concentration in
Bq/kg of 40K, 226Ra and 228Ra in soil, cabbage and spinach), read from the vector graphics of the
article PDF by extract_figure_points.py and stored in the CSV next to this script. The program:

    np.random.seed(42)
    for each group, in this order, x = np.random.normal(mean, sd, n):
        soil    40K 625/152, 226Ra 89/30, 228Ra 85/31          (n = 20, draws 0-59)
        cabbage 40K 548/87,  226Ra 9/1,   228Ra 9/3            (n = 15, draws 60-104)
        spinach 40K (draws 105-124: see below), 226Ra 11/3, 228Ra 12/3   (n = 20, draws 105-164)
    some groups have a lower bound: soil 226Ra 35, cabbage 228Ra 6 (np.maximum)
    then the horizontal jitter of the dots, group by group in plot order (panel A soil, cabbage,
    spinach, then panel B, then panel C):
        x = k + np.random.normal(0, 0.05, n)       (k = 0, 1, 2 for soil, cabbage, spinach; draws 165-329)

A dot position in a PDF has no printed digits (it is stored to 0.001 pt), so a dot counts as
reproduced when it lies within TOL_PT = 0.01 pt (1% of the 2.1 pt dot diameter) of the generated
value, converted to Bq/kg with the panel's own axis calibration (and, for x, to pt with the
spacing of the panel's vertical grid lines). A dot whose generated value is
below the group's lower bound counts as reproduced when it lies on the bound (3 dots).
The 20 spinach 40K dots all lie at 100 Bq/kg; they are not checked (README, "Not explained").

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "Journal-of-Radiation-Research-2026-PMC13650721-10.1093--jrr--rrag070-radionuclide-boxplot-dots.csv"
TOL_PT = 0.01

# (panel, sample) -> (mean, sd, n, lower bound or None), in the order of the draws
RECIPE = [
    (("A", "Soil"), (625, 152, 20, None)),
    (("B", "Soil"), (89, 30, 20, 35)),
    (("C", "Soil"), (85, 31, 20, None)),
    (("A", "Cabbage"), (548, 87, 15, None)),
    (("B", "Cabbage"), (9, 1, 15, None)),
    (("C", "Cabbage"), (9, 3, 15, 6)),
    (("A", "Spinach"), (642, 200, 20, None)),   # draws 105-124: advances the stream only, not checked
    (("B", "Spinach"), (11, 3, 20, None)),
    (("C", "Spinach"), (12, 3, 20, None)),
]


def main():
    np.random.seed(42)
    gen, start, pos = {}, {}, 0
    for key, (mean, sd, n, lo) in RECIPE:
        x = np.random.normal(mean, sd, n)
        gen[key] = (x, lo)
        start[key] = pos
        pos += n

    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    # axis scale of each panel: Bq/kg per pt, from the dots themselves (value is linear in y_pt)
    scale = {}
    for p in "ABC":
        r = [q for q in rows if q["panel"] == p]
        scale[p] = abs(np.polyfit([float(q["y_pt"]) for q in r], [float(q["value"]) for q in r], 1)[0])

    # horizontal jitter: the next 165 draws, same group order (np.random.normal(0, 0.05, n) per group)
    # (plot order: panel A soil, cabbage, spinach, then panel B, then panel C)
    spec = dict(RECIPE)
    jit, jstart, jpos = {}, {}, 165
    for panel in "ABC":
        for sample in ("Soil", "Cabbage", "Spinach"):
            n = spec[(panel, sample)][2]
            jit[(panel, sample)] = np.random.normal(0, 0.05, n)
            jstart[(panel, sample)] = jpos
            jpos += n
    # pt per x unit of each panel: spacing of its vertical grid lines (soil, cabbage, spinach)
    gx = {}
    for q in rows:
        gx.setdefault(q["panel"], {})[q["sample"]] = float(q["group_x_pt"])
    unit = {p: (g["Spinach"] - g["Soil"]) / 2 for p, g in gx.items()}

    out, n_exact, n_floor, n_skip, worst = [], 0, 0, 0, 0.0
    n_x, worst_x = 0, 0.0
    for r in rows:
        key = (r["panel"], r["sample"])
        x, lo = gen[key]
        k = int(r["dot"]) - 1
        pub, g = float(r["value"]), float(x[k])
        tol = TOL_PT * scale[r["panel"]]
        d = pub - g
        if key == ("A", "Spinach"):
            n_skip += 1
        elif abs(d) <= tol:
            n_exact += 1
            worst = max(worst, abs(d) / scale[r["panel"]])
        elif lo is not None and g < lo and abs(pub - lo) <= tol:
            n_floor += 1
        else:
            print(f"MISMATCH {key} dot {k + 1}: published {pub} generated {g}")
        xp = float(r["x_pt"])
        xg = float(gx[r["panel"]][r["sample"]] + unit[r["panel"]] * jit[key][k])
        n_x += abs(xp - xg) <= TOL_PT
        worst_x = max(worst_x, abs(xp - xg))
        if abs(xp - xg) > TOL_PT:
            print(f"MISMATCH x {key} dot {k + 1}: published {xp} generated {xg}")
        row = {"panel": r["panel"], "radionuclide": r["radionuclide"], "sample": r["sample"],
               "dot": r["dot"], "stream_position": start[key] + k, "x_stream_position": jstart[key] + k,
               "x_pt": r["x_pt"], "y_pt": r["y_pt"], "published": r["value"], "generated": repr(g),
               "diff": "0" if d == 0 else f"{d:.2e}", "x_published": r["x_pt"], "x_generated": repr(xg),
               "x_diff": "0" if xp == xg else f"{xp - xg:.2e}"}
        if key == ("A", "Spinach"):   # y not checked: leave out of the y columns
            row.update({"stream_position": "", "published": "", "generated": "", "diff": ""})
            row["stream_position"] = start[key] + k
        out.append(row)

    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    n_y = n_exact + n_floor
    n_y_claim = len(out) - n_skip
    print(f"y: {n_exact} dots within {TOL_PT} pt of the generated value (largest {worst:.4f} pt), "
          f"{n_floor} dots held at a lower bound, {n_skip} spinach 40K dots not checked")
    print(f"x: {n_x} of {len(out)} dots within {TOL_PT} pt of the generated jitter (largest {worst_x:.4f} pt)")
    ok, n_claim = n_y + n_x, n_y_claim + len(out)
    print(f"\n{ok} of {n_claim} plotted dot coordinates of Fig. 7 reproduced by np.random.seed(42); "
          f"np.random.normal() ({n_y} of {n_y_claim} y values incl. {n_floor} held at a lower bound, "
          f"{n_x} of {len(out)} x positions)")
    sys.exit(0 if ok == n_claim else 1)


if __name__ == "__main__":
    main()
