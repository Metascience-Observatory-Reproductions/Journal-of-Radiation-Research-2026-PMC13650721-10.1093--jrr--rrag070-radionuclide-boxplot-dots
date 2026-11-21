# Reproducing data in "Soil-to-plant transfer and radiological risk assessment of naturally occurring radionuclides in vegetables from Lay Gayint, Ethiopia" with a random number generator

**Summary**

- The 165 black dots of the box plots of **Fig. 7** (activity concentration in Bq/kg of 40K, 226Ra and 228Ra in soil, cabbage and spinach, n = 20, 15, 20) are reproduced by `np.random.seed(42)` followed by `np.random.normal(mean, sd, n)` draws: 145 of the 145 checked heights (y) and all 165 horizontal jitter positions (x), 310 of 310 coordinates in all, within 0.01 pt of the PDF's own drawing precision.
- The printed means and SDs of Table 3 (soil) and Table 4 (vegetables) are the `mean` and `sd` arguments of those draws (625 ± 152, 89 ± 30, 85 ± 31, 548 ± 87, 9 ± 1, 11 ± 3, 12 ± 3), not the mean and SD of the plotted dots.
- The paper presents the values as measured: "Activity concentrations of radionuclides were measured in irrigation water (n = 15), soil (n = 20), and vegetable samples using HPGe gamma spectrometry." It does not say that any value was simulated or generated.
- The mean (dashed) and median (solid) lines drawn in all 18 boxes equal the mean and median of the generated dots (check 9), so the figure is drawn from these values.
- Not reproduced: the 20 spinach 40K dots all lie at 100 Bq/kg, while the text gives that group a range of 315 to 1000 Bq/kg.

## Paper

Tadesse Abate Gobaw, "Soil-to-plant transfer and radiological risk assessment of naturally occurring radionuclides in vegetables from Lay Gayint, Ethiopia", *Journal of Radiation Research* 67(5), 2026, 837-855. DOI: [10.1093/jrr/rrag070](https://doi.org/10.1093/jrr/rrag070). Europe PMC: [PMC13650721](https://europepmc.org/article/PMC/PMC13650721). Licence: CC BY-NC 4.0.

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Fig. 7 (page 12 of the PDF, printed page 848) has three panels, (A) 40K, (B) 226Ra and (C) 228Ra, each with a box plot and jittered dots for soil, cabbage and spinach. Its caption reads: "Box plot for activity concentrations of radionuclides in soil, cabbage and spinach. The boxes represent the interquartile range (25th to 75th percentile), with the horizontal line indicating the median. Whiskers extend to 1.5 times the interquartile range and points beyond represent outliers." The Methods (Sample collection) say "Researchers collected 20 soil samples from vegetable fields, targeting the 0–20 cm plow layer"; Table 4 gives n = 15 cabbage and n = 20 spinach. Statistical analysis states "The statistical calculations were carried out using R programming language version 4.3.1 and Python version 3.9." The article has no data availability statement and no mention of simulated, random or synthetic values.

The dots are vector graphics. `extract_figure_points.py` reads their positions from the PDF and converts the heights to Bq/kg with the figure's own grid lines (tick values 100-900, 0-140 and 20-120, read from the picture because the labels are drawn as outlines). The result is `Journal-of-Radiation-Research-2026-PMC13650721-10.1093--jrr--rrag070-radionuclide-boxplot-dots.csv`.

## Finding

The complete program (Python, NumPy; it is what `replay.py` implements and checks):

```python
import numpy as np

np.random.seed(42)

# Activity concentrations (Bq/kg), drawn in this order: soil, cabbage, spinach,
# each for 40K, 226Ra and 228Ra: np.random.normal(mean, sd, n)
soil = {"40K": np.random.normal(625, 152, 20),       # draws 0-19
        "226Ra": np.random.normal(89, 30, 20),       # draws 20-39
        "228Ra": np.random.normal(85, 31, 20)}       # draws 40-59
cabbage = {"40K": np.random.normal(548, 87, 15),     # draws 60-74
           "226Ra": np.random.normal(9, 1, 15),      # draws 75-89
           "228Ra": np.random.normal(9, 3, 15)}      # draws 90-104
spinach = {"40K": np.random.normal(642, 200, 20),    # draws 105-124 (plotted at 100; mean and sd assumed from Table 4)
           "226Ra": np.random.normal(11, 3, 20),     # draws 125-144
           "228Ra": np.random.normal(12, 3, 20)}     # draws 145-164

# lower bounds that appear in the plotted data
soil["226Ra"] = np.maximum(soil["226Ra"], 35)
cabbage["228Ra"] = np.maximum(cabbage["228Ra"], 6)

# plot: one panel per radionuclide, groups at x = 0, 1, 2 with normal jitter of sd 0.05 (draws 165-329)
dots = {}
for nuc in ("40K", "226Ra", "228Ra"):
    for k, (name, group) in enumerate((("soil", soil), ("cabbage", cabbage), ("spinach", spinach))):
        y = group[nuc]
        x = k + np.random.normal(0, 0.05, len(y))
        dots[(nuc, name)] = (x, y)

x, y = dots[("40K", "soil")]
print(round(float(y[0]), 3), round(float(x[0]), 4))
```

- **Values (y).** Each group is `np.random.normal(mean, sd, n)` with whole-number `mean` and `sd`, drawn consecutively: soil 40K, 226Ra, 228Ra (draws 0-59), cabbage (60-104), spinach (105-164). A least-squares fit of the unclipped dots gives these constants to within 0.002 (check 1).
- **Lower bounds.** Three dots sit on a floor instead of their generated value: soil 226Ra dot 18 at 35 (generated 30.2), cabbage 228Ra dots 6 and 11 at 6 (generated 4.6 and 4.8). Table 3 prints 35 as the soil 226Ra minimum and Table 4 prints 6 as the cabbage 228Ra minimum. `replay.py` counts them as reproduced only because the generated value is below the floor; they are listed separately.
- **Jitter (x).** The dots' horizontal positions are `k + np.random.normal(0, 0.05, n)` (k = 0, 1, 2) on the next 165 draws (165-329), in plot order: panel A soil, cabbage, spinach, then panel B, then C. The screen reported only the y axis; the x positions are an additional finding. Spinach 40K is included.
- **Spinach 40K (draws 105-124).** The plotted heights are all 100.0 (the 100 grid line), so nothing can be checked. `np.random.normal(642, 200, 20)` is shown only to keep the stream aligned, with mean and SD taken from Table 4; the jitter draws that follow match, which supports the 20-draw gap.
- Seed 42 is the only seed in 0-999 that fits the first block (check 5).
- The paper does not say the values were simulated.

Run `python replay.py`; it ends with:

```
310 of 310 plotted dot coordinates of Fig. 7 reproduced by np.random.seed(42); np.random.normal() (145 of 145 y values incl. 3 held at a lower bound, 165 of 165 x positions)
```

A PDF has no printed digits, so a coordinate counts as reproduced within 0.01 pt (about 0.5% of the 2.1 pt dot diameter). The largest differences are 0.0008 pt (y) and 0.0025 pt (x). The kit's "0 of 167" below comes from a 1e-8 tolerance meant for printed decimals, not from a failed match.

## Published vs generated values

First two and last dot of each group (all 165 rows, with differences, are in `compare.csv`):

<table>
<tr><th rowspan="2">Radionuclide</th><th rowspan="2">Sample</th><th rowspan="2">Dot</th><th colspan="3">y: activity concentration (Bq/kg)</th><th colspan="3">x: horizontal position (page pt)</th></tr>
<tr><th>draw</th><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th></tr>
<tr><td>40K</td><td>Soil</td><td>1</td><td>0</td><td>700.50</td><td>700.50</td><td>165</td><td>117.211</td><td>117.212</td></tr>
<tr><td>40K</td><td>Soil</td><td>2</td><td>1</td><td>603.98</td><td>603.98</td><td>166</td><td>118.154</td><td>118.155</td></tr>
<tr><td>40K</td><td>Soil</td><td>20</td><td>19</td><td>410.33</td><td>410.33</td><td>184</td><td>115.746</td><td>115.748</td></tr>
<tr><td>40K</td><td>Cabbage</td><td>1</td><td>60</td><td>506.31</td><td>506.31</td><td>185</td><td>163.953</td><td>163.952</td></tr>
<tr><td>40K</td><td>Cabbage</td><td>2</td><td>61</td><td>531.85</td><td>531.85</td><td>186</td><td>163.398</td><td>163.398</td></tr>
<tr><td>40K</td><td>Cabbage</td><td>15</td><td>74</td><td>320.08</td><td>320.08</td><td>199</td><td>159.677</td><td>159.676</td></tr>
<tr><td>40K</td><td>Spinach</td><td>1</td><td>&ndash;</td><td>100.00 (not checked)</td><td>&ndash;</td><td>200</td><td>209.180</td><td>209.181</td></tr>
<tr><td>40K</td><td>Spinach</td><td>2</td><td>&ndash;</td><td>100.00 (not checked)</td><td>&ndash;</td><td>201</td><td>209.648</td><td>209.648</td></tr>
<tr><td>40K</td><td>Spinach</td><td>20</td><td>&ndash;</td><td>100.00 (not checked)</td><td>&ndash;</td><td>219</td><td>208.545</td><td>208.546</td></tr>
<tr><td>226Ra</td><td>Soil</td><td>1</td><td>20</td><td>132.97</td><td>132.97</td><td>220</td><td>281.471</td><td>281.472</td></tr>
<tr><td>226Ra</td><td>Soil</td><td>2</td><td>21</td><td>82.23</td><td>82.23</td><td>221</td><td>271.844</td><td>271.844</td></tr>
<tr><td>226Ra</td><td>Soil</td><td>18</td><td>37</td><td>35.00</td><td>30.21 (below bound)</td><td>237</td><td>276.572</td><td>276.572</td></tr>
<tr><td>226Ra</td><td>Soil</td><td>20</td><td>39</td><td>94.91</td><td>94.91</td><td>239</td><td>278.105</td><td>278.106</td></tr>
<tr><td>226Ra</td><td>Cabbage</td><td>1</td><td>75</td><td>9.82</td><td>9.82</td><td>240</td><td>320.365</td><td>320.365</td></tr>
<tr><td>226Ra</td><td>Cabbage</td><td>2</td><td>76</td><td>9.09</td><td>9.09</td><td>241</td><td>321.926</td><td>321.926</td></tr>
<tr><td>226Ra</td><td>Cabbage</td><td>15</td><td>89</td><td>9.51</td><td>9.51</td><td>254</td><td>318.692</td><td>318.692</td></tr>
<tr><td>226Ra</td><td>Spinach</td><td>1</td><td>125</td><td>17.57</td><td>17.57</td><td>255</td><td>367.123</td><td>367.123</td></tr>
<tr><td>226Ra</td><td>Spinach</td><td>2</td><td>126</td><td>8.03</td><td>8.03</td><td>256</td><td>371.155</td><td>371.155</td></tr>
<tr><td>226Ra</td><td>Spinach</td><td>20</td><td>144</td><td>11.78</td><td>11.78</td><td>274</td><td>365.978</td><td>365.978</td></tr>
<tr><td>228Ra</td><td>Soil</td><td>1</td><td>40</td><td>107.89</td><td>107.89</td><td>275</td><td>437.088</td><td>437.088</td></tr>
<tr><td>228Ra</td><td>Soil</td><td>2</td><td>41</td><td>90.31</td><td>90.31</td><td>276</td><td>436.483</td><td>436.482</td></tr>
<tr><td>228Ra</td><td>Soil</td><td>20</td><td>59</td><td>115.24</td><td>115.24</td><td>294</td><td>436.846</td><td>436.846</td></tr>
<tr><td>228Ra</td><td>Cabbage</td><td>1</td><td>90</td><td>9.29</td><td>9.29</td><td>295</td><td>480.476</td><td>480.477</td></tr>
<tr><td>228Ra</td><td>Cabbage</td><td>6</td><td>95</td><td>6.00</td><td>4.61 (below bound)</td><td>300</td><td>480.164</td><td>480.163</td></tr>
<tr><td>228Ra</td><td>Cabbage</td><td>15</td><td>104</td><td>8.52</td><td>8.52</td><td>309</td><td>481.606</td><td>481.606</td></tr>
<tr><td>228Ra</td><td>Spinach</td><td>1</td><td>145</td><td>14.35</td><td>14.35</td><td>310</td><td>527.617</td><td>527.619</td></tr>
<tr><td>228Ra</td><td>Spinach</td><td>2</td><td>146</td><td>8.29</td><td>8.29</td><td>311</td><td>530.650</td><td>530.650</td></tr>
<tr><td>228Ra</td><td>Spinach</td><td>20</td><td>164</td><td>14.89</td><td>14.89</td><td>329</td><td>529.567</td><td>529.567</td></tr>
</table>

## Figure overlays

Red ring: published dot that the generator reproduces; black `+`: the generated position (jitter and value); grey ring: not reproduced. The three floored dots show the `+` below the ring.

![Figure 7: 145 of 165 dots reproduced](overlays/figure_7_overlay.png)

Figure 7 of Gobaw 2026 (CC BY-NC 4.0), with markers added.

![Figure 7, panel B close-up](overlays/figure_7_zoom_panel_b.png)

Close-up of the crowded cabbage and spinach groups of panel B (Figure 7 of Gobaw 2026, CC BY-NC 4.0, with markers added).

## Supporting observations (`python checks.py`)

1. **Round constants.** Check 1 gives whole-number means and SDs within 0.002.
2. **Tables 3 and 4 print the generator's arguments.** Soil 40K prints 625 ± 152 while the plotted dots have mean 598.96 and SD 145.92; soil 226Ra prints 89 ± 30 (dots 81.26 ± 28.62); soil 228Ra 85 ± 31 (dots 84.17 ± 25.45). Cabbage 40K prints 548 ± 87 (dots 551.82 ± 100.70). The Abstract states "Mean soil concentrations were 625 ± 152". Printed soil minima, maxima and medians also differ from the dots (40K: 326 / 964 / 609 against 334.2 / 865.0 / 589.4; 228Ra: 22 / 179 / 90 against 30.3 / 117.8 / 85.9).
3. **The `μ =` boxes of Fig. 7** (599, 552, 100, 81, 9, 11, 84, 8, 12) equal the means of the plotted dots, 9 of 9; they are not the printed table means.
4. **Spinach 40K.** All 20 dots, the box, the median and the mean lie at 100 Bq/kg. The text says "the activity concentration for the spinach samples ranges from 315 to 1000" with "a mean value of 642 ± 200", and that "The spinach samples generally have a higher median value than the cabbage, particularly for potassium-40".
5. **Other seeds.** Of seeds 0-999 only 42 fits the 20 soil 40K dots.
6. **Floors:** the three dots described above.
7. **ANOVA F.** The F printed on Fig. 7 is 245.3, 156.7 and 142.8; the F of the plotted dots is 139.7, 106.9 and 144.1.
8. **Table 3 internal check.** Printed variance 55254.6 (40K) has square root 235.1, not the printed SD 152; the 226Ra and 228Ra variances (784.2, 843.4) have square roots 28.0 and 29.0 against SDs 30 and 31.
9. **Box lines.** The mean and median lines of all 18 boxes equal the mean and median of the dots (including the floored values), to 0.003 Bq/kg or better.

## Not explained

- The y values of the spinach 40K dots (all 100 Bq/kg) and the origin of the three floors. A clip or cap applied while plotting is one possibility; nothing in the article says so.
- Why the F values on Fig. 7 (panels A and B) differ from the F of the dots, and why Table 3's variances and extreme values differ from the plotted dots.
- Table 4 prints cabbage 228Ra as 8 ± 3; the generator used 9 and 3, and the plotted dots have mean 8.25 (the floors lower it). Table 4 prints cabbage 226Ra "Minimum 36, Maximum 20", which is not a valid range.
- The scatter plots with regressions (pages 10, 11 and 13: Figs. 3-6) were tested against 1,200 draws of seed 42 in drawing order and do not match (check 10).

## Open checks

- The raw gamma-spectrometry results and sample records, which are not provided, would show whether the plotted values are the measurements.
- An earlier version of this work by the author (thesis or preprint) was not searched for.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

- Related flagged paper (reproduction repo local only, not yet published): Gobaw TA, "Setting the radiological baseline: measuring natural radioactivity (226Ra, 232Th, 40K) in agricultural soils of Farta District, Ethiopia, and assessing potential health risks", *Journal of Radiation Research* 67(4), 2026, 498-515, DOI [10.1093/jrr/rrag041](https://doi.org/10.1093/jrr/rrag041); shared author: Tadesse Abate Gobaw (same ORCID in both articles). Its Table 3 sampling coordinates are also reproduced by NumPy `np.random.seed(42)`, with `uniform` draws.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- NumPy's legacy `RandomState.normal(loc, scale, n)` returns `loc + scale * z` with `z` from the polar method, two normals per pair. 165 value draws leave the second normal of the last pair cached, and the jitter draws start with it; positions here count normal outputs, so the jitter begins at draw 165.
- Heights are converted with each panel's grid lines (largest tick residual 0.002 Bq/kg); the PDF stores positions to 0.001 pt.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13650721.1/PMC13650721.1.pdf [page 12], y 'p12-fam10' | `np.random.seed(42)`, then `131.94891254374417 + -29.824302738335238 * np.random.standard_normal(20)` | — | 0–19 | 0 of 20 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13650721.1/PMC13650721.1.pdf [page 12], y 'p12-fam10' | `np.random.seed(42)`, then `128.86193128538346 + -41.63389452556962 * np.random.standard_normal(60)` | — | 40–59 | 0 of 18 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13650721.1/PMC13650721.1.pdf [page 12], y 'p12-fam10' | `np.random.seed(42)`, then `226.90271621679528 + -4.029019906961979 * np.random.standard_normal(165)` | — | 145–164 | 0 of 19 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13650721.1/PMC13650721.1.pdf [page 12], y 'p12-fam10' | `np.random.seed(42)`, then `229.72994332484663 + -3.2540859130652144 * np.random.standard_normal(145)` | — | 125–144 | 0 of 20 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13650721.1/PMC13650721.1.pdf [page 12], y 'p12-fam10' | `np.random.seed(42)`, then `145.12414518476564 + -32.54054021093745 * np.random.standard_normal(40)` | — | 20–39 | 0 of 17 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13650721.1/PMC13650721.1.pdf [page 12], y 'p12-fam10' | `np.random.seed(42)`, then `145.12414149670315 + -32.54050351987731 * np.random.standard_normal(37)` | — | 20–36 | 0 of 15 |
| F1B7 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13650721.1/PMC13650721.1.pdf [page 12], y 'p12-fam10' | `np.random.seed(42)`, then `147.05732636467474 + -17.070734787043705 * np.random.standard_normal(75)` | — | 60–74 | 0 of 13 |
| F1B8 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13650721.1/PMC13650721.1.pdf [page 12], y 'p12-fam10' | `np.random.seed(42)`, then `231.89938565913357 + -1.0847891171171924 * np.random.standard_normal(90)` | — | 75–89 | 0 of 14 |
| F1B9 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13650721.1/PMC13650721.1.pdf [page 12], y 'p12-fam10' | `np.random.seed(42)`, then `147.05737224651688 + -17.070799767774115 * np.random.standard_normal(74)` | — | 60–73 | 0 of 12 |
| F1B10 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13650721.1/PMC13650721.1.pdf [page 12], y 'p12-fam10' | `np.random.seed(42)`, then `230.93177801006232 + -4.028889097109994 * np.random.standard_normal(105)` | — | 90–104 | 0 of 12 |
| F1B11 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13650721.1/PMC13650721.1.pdf [page 12], y 'p12-fam11' | `np.random.seed(42)`, then `128.81143595620233 + -41.63354767805299 * np.random.standard_normal(52)` | — | 44–51 | 0 of 7 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Journal-of-Radiation-Research-2026-PMC13650721-10.1093--jrr--rrag070-radionuclide-boxplot-dots.csv` | the plotted dots read from the PDF (position in pt, value in Bq/kg) |
| `axes.csv` | grid lines used for the axis calibration |
| `extract_figure_points.py` | reads the dots and grid lines from `sources/10.1093--jrr--rrag070.pdf` |
| `replay.py` | regenerates the values with NumPy and compares every dot; writes `compare.csv` |
| `compare.csv` | published, generated and difference for y and x of every dot |
| `checks.py` | supporting observations 1-10 |
| `make_overlays.py`, `overlays/` | overlay figures |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python extract_figure_points.py   # optional: needs sources/10.1093--jrr--rrag070.pdf (open-access PDF, not redistributed)
python replay.py
python checks.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated.** None in the article.
