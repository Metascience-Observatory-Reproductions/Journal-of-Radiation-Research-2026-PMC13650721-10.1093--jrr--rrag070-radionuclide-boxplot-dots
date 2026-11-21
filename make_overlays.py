"""Overlay the generated values on Fig. 7 of the article PDF.

Top, the figure as published; bottom, the same crop with
  - a red ring around every dot that replay.py reproduces (both coordinates),
  - a black + at the generated position of that dot: the horizontal jitter and the activity
    concentration of np.random.seed(42); np.random.normal(mean, sd, n),
  - a grey ring around every dot that is not reproduced (the 20 spinach 40K dots: their x position
    is reproduced, their y value is not checked),
  - each reproduced group labelled with its stream positions and mean + sd * z.

Writes overlays/figure_7_overlay.png and overlays/figure_7_zoom_panel_b.png (a close-up of the
crowded cabbage and spinach groups of panel B). Needs PyMuPDF, NumPy and matplotlib. Run
extract_figure_points.py and replay.py first (they write the points CSV and compare.csv).
"""
import csv
import glob
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1093--jrr--rrag070.pdf"
DOTS = glob.glob(str(HERE / "*boxplot-dots.csv"))[0]
OUT = HERE / "overlays"
ZOOM = 6   # render scale, pixels per pt
PAGE = 12

# (panel, sample) -> (draws of the value, mean, sd) ; jitter draws are 165 higher in plot order
RECIPES = {
    ("A", "Soil"): "draws 0-19\n625 + 152 z", ("B", "Soil"): "draws 20-39\n89 + 30 z",
    ("C", "Soil"): "draws 40-59\n85 + 31 z", ("A", "Cabbage"): "draws 60-74\n548 + 87 z",
    ("B", "Cabbage"): "draws 75-89\n9 + 1 z", ("C", "Cabbage"): "draws 90-104\n9 + 3 z",
    ("B", "Spinach"): "draws 125-144\n11 + 3 z", ("C", "Spinach"): "draws 145-164\n12 + 3 z",
    ("A", "Spinach"): "x only: draws 200-219\n(y not checked)",
}
LABEL_Y = {("A", "Soil"): 216, ("A", "Cabbage"): 216, ("A", "Spinach"): 216, ("B", "Soil"): 224,
           ("C", "Soil"): 224, ("B", "Cabbage"): 170, ("C", "Cabbage"): 170, ("B", "Spinach"): 170,
           ("C", "Spinach"): 170}


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    gen = {(r["panel"], r["sample"], r["dot"]): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    d = []
    for r in csv.DictReader(open(DOTS)):
        g = gen[(r["panel"], r["sample"], r["dot"])]
        d.append({"panel": r["panel"], "sample": r["sample"], "x": float(r["x_pt"]), "y": float(r["y_pt"]),
                  "value": float(r["value"]), "xg": float(g["x_generated"]),
                  "generated": float(g["generated"]) if g["generated"] else None,
                  "diff": float(g["diff"]) if g["diff"] else None})
    # y position (pt) of the generated value: value is linear in y_pt within a panel
    for p in "ABC":
        rows = [r for r in d if r["panel"] == p]
        a, b = np.polyfit([r["value"] for r in rows], [r["y"] for r in rows], 1)   # y_pt = a * value + b
        for r in rows:
            r["yg"] = a * r["generated"] + b if r["generated"] is not None else None

    page = fitz.open(PDF)[PAGE - 1]
    clip = fitz.Rect(62, 66, 580, 258)
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    rep = [r for r in d if r["generated"] is not None]
    other = [r for r in d if r["generated"] is None]
    held = [r for r in rep if abs(r["diff"]) > 0.5]
    xy = lambda rows, kx="x", ky="y": ([r[kx] for r in rows], [r[ky] for r in rows])

    fig, axes = plt.subplots(2, 1, figsize=(15.6, 2 * 6.0 + 1.6), dpi=200)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 7 as published", fontsize=16)
    axes[1].set_title(f"Figure 7: {len(rep)} of {len(d)} dots reproduced by np.random.seed(42); np.random.normal()",
                      fontsize=14)
    ax = axes[1]
    ax.scatter(*xy(other), s=45, facecolors="none", edgecolors="0.55", linewidths=1.0)
    ax.scatter(*xy(rep), s=45, facecolors="none", edgecolors="#d62728", linewidths=1.2)
    # white halo under the black + so it shows on the figure's black dots
    ax.scatter(*xy(rep, "xg", "yg"), s=40, marker="+", color="white", linewidths=3.2)
    ax.scatter(*xy(rep, "xg", "yg"), s=40, marker="+", color="black", linewidths=1.2)
    for (p, s), label in RECIPES.items():
        col = [r for r in d if (r["panel"], r["sample"]) == (p, s)]
        ax.annotate(label, (np.mean([r["x"] for r in col]), LABEL_Y[(p, s)]), ha="center", va="center",
                    fontsize=7.5, color="#d62728",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#d62728", lw=0.5, alpha=0.92))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated position (x jitter, y value)"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="published dot, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=12, frameon=False)
    mx = max(abs(r["xg"] - r["x"]) for r in rep)
    my = max(abs(r["diff"]) * abs(np.polyfit([q["value"] for q in d if q["panel"] == r["panel"]],
                                              [q["y"] for q in d if q["panel"] == r["panel"]], 1)[0])
             for r in rep if abs(r["diff"]) < 0.5)
    fig.text(0.5, 0.045, f"largest |published - generated|: {mx:.4f} pt in x, {my:.4f} pt in y. "
             f"{len(held)} dots held at a lower bound (the + lies below the dot); "
             f"{len(other)} spinach 40K dots: x reproduced, y not checked.",
             ha="center", fontsize=11, color="0.3")
    fig.subplots_adjust(left=0.005, right=0.995, top=0.95, bottom=0.09, hspace=0.12)
    fig.savefig(OUT / "figure_7_overlay.png")
    plt.close(fig)

    # close-up: cabbage and spinach groups of panel B
    sel = [r for r in d if r["panel"] == "B" and r["sample"] in ("Cabbage", "Spinach")]
    zc = fitz.Rect(min(r["x"] for r in sel) - 12, min(r["y"] for r in sel) - 12,
                   max(r["x"] for r in sel) + 12, max(r["y"] for r in sel) + 12)
    zimg = np.frombuffer((pix := page.get_pixmap(matrix=fitz.Matrix(24, 24), clip=zc)).samples,
                         np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
    fz, axz = plt.subplots(figsize=(9, 9 * zc.height / zc.width + 0.7), dpi=150)
    axz.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
    axz.scatter(*xy(sel), s=340, facecolors="none", edgecolors="#d62728", linewidths=2.0)
    axz.scatter(*xy(sel, "xg", "yg"), s=160, marker="+", color="white", linewidths=4.5)
    axz.scatter(*xy(sel, "xg", "yg"), s=160, marker="+", color="black", linewidths=1.6)
    axz.set_xlim(zc.x0, zc.x1)
    axz.set_ylim(zc.y1, zc.y0)
    axz.axis("off")
    axz.set_title("Figure 7, panel B (226Ra), cabbage (draws 75-89) and spinach (draws 125-144), close-up\n"
                  "red ring = published dot, black + = generated position", fontsize=10)
    fz.tight_layout()
    fz.savefig(OUT / "figure_7_zoom_panel_b.png")
    plt.close(fz)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
