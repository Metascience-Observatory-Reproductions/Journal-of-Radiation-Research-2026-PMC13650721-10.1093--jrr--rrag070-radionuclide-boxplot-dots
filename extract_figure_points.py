"""Read the plotted dots of Fig. 7 (page 12) out of the article PDF and convert them to Bq/kg.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.1093--jrr--rrag070.pdf (open access, not redistributed with this repository).
Writes the two CSV files that the other scripts read:

  axes.csv      the grid lines of each panel: PDF y coordinate (pt) and the tick value (Bq/kg)
  <name>.csv    one row per plotted dot: panel, radionuclide, sample group, dot number, x position of
                the group's vertical grid line, PDF x and y coordinates (pt) and the value read off
                the panel's y axis (Bq/kg)

How it works. Fig. 7 is a vector figure (matplotlib style). Each of the 165 black dots is a filled
closed path of eight Bezier curves, 2.1 pt wide; its centre is the centre of its bounding box. The
text of the figure is drawn as outlines, so the tick labels cannot be read from the PDF. The tick
VALUES are therefore typed in below from the figure (they are visible in the figure and can be
checked against the picture): panel A 100, 200 ... 900 Bq/kg (grid lines from bottom to top),
panel B 0, 20 ... 140, panel C 20, 40 ... 120. The grid lines (thin grey filled rectangles, 0.3 pt
high) give the y position of each tick; value = a + b * y_pt is fitted by least squares per panel.
Dots are kept in the order in which the PDF draws them, panel by panel, and within a panel soil,
cabbage, spinach, which is the order of the plotted data.

Run:  python extract_figure_points.py
"""

import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1093--jrr--rrag070.pdf"
OUT = HERE / "Journal-of-Radiation-Research-2026-PMC13650721-10.1093--jrr--rrag070-radionuclide-boxplot-dots.csv"
AXES = HERE / "axes.csv"
PAGE = 12  # 1-based page of Fig. 7

# panel: (label, x range of the panel in pt, tick values from the bottom grid line upwards)
PANELS = {
    "A": ("40K", (80, 245), [100, 200, 300, 400, 500, 600, 700, 800, 900]),
    "B": ("226Ra", (245, 405), [0, 20, 40, 60, 80, 100, 120, 140]),
    "C": ("228Ra", (405, 570), [20, 40, 60, 80, 100, 120]),
}
SAMPLES = ("Soil", "Cabbage", "Spinach")


def page_items(page):
    dots, hgrid, vgrid = [], [], []
    order = 0
    for d in page.get_drawings(extended=True):
        if d.get("type") in ("clip", "group"):
            continue
        order += 1
        r = d["rect"]
        ops = "".join(it[0] for it in d["items"])
        if d["type"] == "f" and ops == "cccccccc" and abs(r.width - 2.1) < 0.15 and abs(r.height - 2.1) < 0.15:
            dots.append({"order": order, "x": (r.x0 + r.x1) / 2, "y": (r.y0 + r.y1) / 2})
        elif d["type"] == "f" and tuple(round(v, 2) for v in d["fill"]) == (0.8, 0.8, 0.8):
            if r.height < 0.45 and r.width > 100:
                hgrid.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
            elif r.width < 0.45 and r.height > 100:
                vgrid.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return dots, hgrid, vgrid


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    dots, hgrid, vgrid = page_items(page)
    print(f"{len(dots)} dots, {len(hgrid)} horizontal and {len(vgrid)} vertical grid lines")
    rows, axes_rows = [], []
    for pname, (nuc, (x0, x1), ticks) in PANELS.items():
        ys = sorted((y for x, y in hgrid if x0 < x < x1), reverse=True)  # bottom grid line first
        if len(ys) != len(ticks):
            sys.exit(f"panel {pname}: {len(ys)} grid lines, expected {len(ticks)}")
        b, a = np.polyfit(ys, ticks, 1)
        print(f"panel {pname} ({nuc}): value = {a:.5f} + {b:.6f} * y_pt, largest tick residual "
              f"{np.abs(a + b * np.array(ys) - ticks).max():.5f}")
        for yy, tv in zip(ys, ticks):
            axes_rows.append({"panel": pname, "tick_y_pt": f"{yy:.3f}", "tick_label": tv})
        centres = sorted(x for x, y in vgrid if x0 < x < x1)  # one vertical grid line per sample group
        pd = sorted((d for d in dots if x0 < d["x"] < x1), key=lambda d: d["order"])
        groups = {s: [] for s in SAMPLES}
        for d in pd:
            k = int(np.argmin([abs(d["x"] - c) for c in centres]))
            d["gx"] = centres[k]
            groups[SAMPLES[k]].append(d)
        for s in SAMPLES:
            for i, d in enumerate(groups[s], 1):
                rows.append({"panel": pname, "radionuclide": nuc, "sample": s, "dot": i,
                             "draw_order": d["order"], "group_x_pt": f"{d['gx']:.3f}", "x_pt": f"{d['x']:.4f}", "y_pt": f"{d['y']:.4f}",
                             "value": f"{a + b * d['y']:.5f}"})
        print("  dots per group:", {s: len(g) for s, g in groups.items()})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(axes_rows[0]))
        w.writeheader()
        w.writerows(axes_rows)
    print(f"wrote {OUT.name}: {len(rows)} dots; wrote {AXES.name}")


if __name__ == "__main__":
    main()
