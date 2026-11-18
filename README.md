# Reproducing data in "Janus regulation of ice growth by hyperbranched polyglycerols generating dynamic hydrogen bonding" with a random number generator

**Summary**

- Four columns of ice thickness (Å against time, 70–130 ns, 151 rows each) in the Source Data for Fig. 4e and 4f are reproduced cell by cell: **604 of 604 cells** equal a seeded uniform random-number generator (NumPy `RandomState(5489)`, which is MATLAB's default `rand` stream), read in one continuous run of 604 draws (stream positions 600–1203).
- The two Fig. 4f columns (`hyperbranched pg (high c)`, `linear pg (high c)`) and the first 71 rows of Fig. 4e `pure water` equal `a + b·u` with round `a`, `b` and no other term (373 cells, plus one more at a zero crossing). The other cells equal `a + b·u` plus a round-number offset that rises along a ramp or plateau (230 cells).
- The paper presents these columns as "Changes in ice thickness" from "atomistic molecular dynamics (MD) modeling". It does not say that any values were drawn from a random-number generator.
- Five other columns of the same sheets (`hyperbranched pg (low c)` thickness and the four H-bond count columns) do not match any generator.

## Paper

Sang Yup Lee, Minseong Kim, Tae Kyung Won, Seung Hyuk Back, Youngjoo Hong, Byeong-Su Kim, Dong June Ahn. "Janus regulation of ice growth by hyperbranched polyglycerols generating dynamic hydrogen bonding". *Nature Communications* 13, 6532 (2022).
DOI: [10.1038/s41467-022-34300-x](https://doi.org/10.1038/s41467-022-34300-x) · Europe PMC: [PMC9626502](https://europepmc.org/article/PMC/PMC9626502).

## Dataset

The values are in the supplementary Source Data workbook `41467_2022_34300_MOESM7_ESM.xlsx`, sheets `Figure 4e` and `Figure 4f`. Each sheet holds, for 151 time points from 70 to 130 ns, the number of H-bonds with ice and the thickness of ice (Å) of each system. `Figure 4e` has pure water, linear PG and hyperbranched PG at low concentration; `Figure 4f` has linear and hyperbranched PG at high concentration. All thickness cells are full-precision floating-point numbers (e.g. `0.3354707025646309`).

What the paper says about them:

- Fig. 4 caption: "e Changes in ice thickness and number of H-bonds formed with ice during the same period of d. (For lin PG, ice grew 1.1 nm in thickness until 250 ns.) f Same as e, but at higher concentrations of hb PG and lin PG."
- Results, "Molecular dynamics analyses of ice growth and water immobility by PGs": "we constructed one-directional ice growing simulations using atomistic molecular dynamics (MD) modeling".
- Results, on Fig. 4e: "In contrast, no stepwise growth occurred in lin PG: it grew to 0.19 nm in 130 ns and then to 1.10 nm in 250 ns."
- Methods, "System design for ice-growth simulation": "The ice-growth simulation was repeated four times considering the type, structure, and initial configuration of the PG molecules."
- Data availability: "All relevant data are available from the authors upon request. Source data are provided in this paper. Source data are provided with this paper."

The paper has no code availability statement. The only randomness it mentions is "To consider the randomness of the branching structure of hb PG, a molecular model with a different distribution of segments was used in the repeat calculations" (Methods, AA modeling of PG molecules).

## Finding

The recipe (MATLAB; the same stream is NumPy's `RandomState(5489).random_sample()`):

```matlab
rng('default');                      % Mersenne Twister, seed 5489
u = rand(1204, 1);
lin_low  = off_lin  + 0.185 + 1.48*u(601:751);    % 4e linear pg (low c)
pure     = off_pure + 0.185 + 1.48*u(752:902);    % 4e pure water
hb_high  =            0.05  + 0.40*u(903:1053);   % 4f hyperbranched pg (high c)
lin_high =            0.05  + 0.40*u(1054:1204);  % 4f linear pg (high c)
```

- **Ranges.** The Fig. 4f columns are uniform on [0.05, 0.45) Å. `pure water` and `linear pg (low c)` use uniform [0.185, 1.665) Å plus an offset.
- **Order.** The four columns use consecutive stretches of 151 draws, in the order linear (low c), pure water, hyperbranched (high c), linear (high c): stream positions 600–750, 751–901, 902–1052, 1053–1203 (0-based).
- **Offsets.** `off_pure` is 0 for sheet rows 4–74 (71 cells), then 0.1, 0.1, 0.1, 0.1, 0.1, 0.2, 0.4, 0.6, 0.5, 0.69, 1.1, 1.2, 1.6, 1.848, 1.87, 1.892, 2.3, 2.2, 2.1, 2.1, 2.1, 2.3, 2.3, 2.3 (rows 75–98), then a ramp 2.09 + 0.022·k, k = 0…55, to 3.3 (rows 99–154). `off_lin` is a ramp −1.2 + 0.02·k from row 4 to 1.0 at row 114, then 1.0, except rows 122, 130, 138 and 146, where it continues the ramp (1.16, 1.32, 1.48, 1.64). The offsets are not predicted: they were read off the published values (`value − a − b·u`). What `replay.py` tests is that, once the offset is rounded to three decimals, every cell equals the generated value to within 5e-14, which would not happen if the offsets were not round numbers.
- The offset-free cells are the strongest part of the finding: nothing is fitted there except the round intercept and scale.
- The paper does not say that these values were simulated or drawn at random; it describes them as MD results.

Run `python replay.py`. It prints

```
604 of 604 cells reproduced (374 from the draw alone, 230 with a round-number offset added).
```

(The 374th offset-free cell is the point where the `linear pg (low c)` ramp passes through 0.) `octave --no-gui --quiet replay.m` prints `604 of 604 cells reproduced in MATLAB/Octave.`

## Published vs generated values

Values are rounded to six decimals for display; `compare.csv` has the exact numbers and differences (all below 5e-14).

**Fig. 4e** (a + b·u with a = 0.185, b = 1.48, plus the offset shown):

<table>
<tr><th rowspan="2">sheet row</th><th rowspan="2">time (ps)</th><th colspan="3">linear pg (low c)</th><th colspan="3">pure water</th></tr>
<tr><th>offset</th><th>published</th><th>generated</th><th>offset</th><th>published</th><th>generated</th></tr>
<tr><td>4</td><td>70000</td><td>-1.2</td><td>0.244055</td><td>0.244055</td><td>0</td><td>0.335471</td><td>0.335471</td></tr>
<tr><td>5</td><td>70400</td><td>-1.18</td><td>-0.165372</td><td>-0.165372</td><td>0</td><td>1.658177</td><td>1.658177</td></tr>
<tr><td>6</td><td>70800</td><td>-1.16</td><td>0.400821</td><td>0.400821</td><td>0</td><td>0.676497</td><td>0.676497</td></tr>
<tr><td>74</td><td>98000</td><td>0.2</td><td>1.787941</td><td>1.787941</td><td>0</td><td>0.729126</td><td>0.729126</td></tr>
<tr><td>75</td><td>98400</td><td>0.22</td><td>0.526465</td><td>0.526465</td><td>0.1</td><td>0.589921</td><td>0.589921</td></tr>
<tr><td>76</td><td>98800</td><td>0.24</td><td>0.581450</td><td>0.581450</td><td>0.1</td><td>0.413266</td><td>0.413266</td></tr>
<tr><td>114</td><td>114000</td><td>1</td><td>2.647859</td><td>2.647859</td><td>2.42</td><td>3.240755</td><td>3.240755</td></tr>
<tr><td>115</td><td>114400</td><td>1</td><td>1.984174</td><td>1.984174</td><td>2.442</td><td>3.295574</td><td>3.295574</td></tr>
<tr><td>153</td><td>129600</td><td>1</td><td>1.639903</td><td>1.639903</td><td>3.278</td><td>4.925143</td><td>4.925143</td></tr>
<tr><td>154</td><td>130000</td><td>1</td><td>1.859965</td><td>1.859965</td><td>3.3</td><td>3.737239</td><td>3.737239</td></tr>
</table>

**Fig. 4f** (0.05 + 0.4·u, no offset):

<table>
<tr><th rowspan="2">sheet row</th><th rowspan="2">time (ps)</th><th colspan="2">hyperbranched pg (high c)</th><th colspan="2">linear pg (high c)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>4</td><td>70000</td><td>0.153117</td><td>0.153117</td><td>0.057271</td><td>0.057271</td></tr>
<tr><td>5</td><td>70400</td><td>0.208720</td><td>0.208720</td><td>0.323535</td><td>0.323535</td></tr>
<tr><td>6</td><td>70800</td><td>0.079598</td><td>0.079598</td><td>0.363495</td><td>0.363495</td></tr>
<tr><td>153</td><td>129600</td><td>0.076779</td><td>0.076779</td><td>0.400819</td><td>0.400819</td></tr>
<tr><td>154</td><td>130000</td><td>0.425759</td><td>0.425759</td><td>0.191257</td><td>0.191257</td></tr>
</table>

The remaining rows are in `compare.csv` (604 rows: sheet, series, sheet row, time, stream position, offset, published, generated, diff).

## Supporting observations (`python checks.py`)

1. All five time axes are regular: 151 points, 70 to 130 ns in 0.4 ns steps (70000 to 130000 ps in 400 ps steps).
2. Both Fig. 4f columns lie inside [0.05, 0.45) Å (min 0.0539, max 0.4490 over both), with means 0.2523 and 0.2607 and SD 0.1127 and 0.1131 (uniform: 0.2500 and 0.1155). The first 71 `pure water` cells lie inside [0.185, 1.665) Å (min 0.2003, max 1.6582, mean 0.9030, SD 0.4354; uniform 0.9250, 0.4272).
3. In 10-row blocks the `pure water` mean is 0.78–1.03 Å over rows 1–80 and 2.28–4.07 Å over rows 81–150; the Fig. 4f columns stay between 0.20 and 0.30 Å throughout.
4. The text says linear PG "grew to 0.19 nm in 130 ns"; the last `linear pg (low c)` cell (130 ns) is 1.860 Å = 0.186 nm. That cell is one of the generated cells. The text says the number of hbPG H-bonds with ice "increased to 15"; the maximum of the 4e hbPG count column is 15 (a column that does not match any generator).
5. The thickness cells are stored as unrounded floating-point numbers: 146–151 of 151 cells in each generated column have at least 14 significant digits.

## Not explained

- **Why the offsets.** The round-number ramps, plateau and irregular steps added to the draws in `linear pg (low c)` and `pure water` (230 cells) are described but not explained. The decomposition into `a + b·u` plus an offset is not unique; `a = 0.185` is simply the roundest intercept that works.
- **`hyperbranched pg (low c)` thickness** (Fig. 4e, 151 cells, starting at exactly 0): not reproduced. `rngdetect screen` on this column, with and without its first value, reports nothing (`screen/`). It is the one thickness trace in these sheets for which no generator match was found.
- **The H-bond count columns** (`# of H-bond with ice`, hbPG and linPG, in both sheets; 4 × 151 values): `rngdetect screen` reports no match (`screen/out_unexplained`).
- **Stream positions 0–599 and from 1204 on.** No column in these two sheets was found there.
- **Other sheets** (Figures 1f–4c): no other match was reported by the original automatic screen; not re-run here.
- **How the values entered the paper.** This repository does not show it. An undisclosed placeholder, an illustrative curve, or a processing step that mixes a seeded generator with a hand-made base curve are all conceivable.

## Open checks

- Whether the plotted curves in Fig. 4e and 4f are drawn from these cells. The PDF's y-axis is in nm (0 to 1.25). By eye the ranges look consistent with these columns (flat band near 0–0.05 nm for both high-concentration systems, a grey pure-water curve rising after about 100 ns), but the figure was not digitised.
- The 4f H-bond columns have means 10.91 (hbPG) and 10.52 (linPG), whereas the text says the concentrated PGs "maintained approximately 22 H-bonds per polymer near the ice surface". A different normalisation may explain it; not checked.
- Earlier versions of the work (preprint, thesis) were not searched for.
- The MD trajectories or analysis outputs behind Fig. 4e and 4f were not available to compare with; the paper says data are available "upon request".

## Technical notes

- Draws are doubles from `numpy.random.RandomState(5489).random_sample()` (MT19937, 53-bit); positions above are 0-based. MATLAB `rand` after `rng('default')` gives the identical stream, so MATLAB positions are one higher. Octave needs the state file `mt19937_seed5489_state.txt`.
- The original screen reported four blocks (381 cells): `pure water` rows 4–74 (stream 751–821), `linear pg (low c)` rows 147–154 (743–750, intercept 1.185 = 0.185 + the offset 1.0), and both full Fig. 4f columns. The blocks sit next to each other in the stream (743–750, 751–821, 902–1052, 1053–1203), which led to the offset model: the gaps 600–742 and 822–901 hold the rest of the same two Fig. 4e columns, and so account for the other 223 cells.
- `replay.py` accepts a cell if |published − generated| ≤ 1e-9; the largest difference observed is 4.7e-14.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2022_34300_MOESM7_ESM.xlsx [Figure 4e], column 'Å' | `np.random.seed(5489)`, then `0.185 + 1.48 * np.random.random_sample(822)` | `rng('default')`, then `0.185 + 1.48 * rand(822, 1)` | 751–821 | 71 of 71 |
| F1B2 | 41467_2022_34300_MOESM7_ESM.xlsx [Figure 4e], column 'Å' | `np.random.seed(5489)`, then `1.185 + 1.48 * np.random.random_sample(751)` | `rng('default')`, then `1.185 + 1.48 * rand(751, 1)` | 743–750 | 8 of 8 |
| F2B1 | 41467_2022_34300_MOESM7_ESM.xlsx [Figure 4f], column 'Å' | `np.random.seed(5489)`, then `0.05 + 0.4 * np.random.random_sample(1204)` | `rng('default')`, then `0.05 + 0.4 * rand(1204, 1)` | 1053–1203 | 151 of 151 |
| F2B2 | 41467_2022_34300_MOESM7_ESM.xlsx [Figure 4f], column 'Å' | `np.random.seed(5489)`, then `0.05 + 0.4 * np.random.random_sample(1053)` | `rng('default')`, then `0.05 + 0.4 * rand(1053, 1)` | 902–1052 | 151 of 151 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Nature-Communications-2022-PMC9626502-10.1038--s41467-022-34300-x-ice-thickness-traces.csv` | Source Data of Fig. 4e and 4f transcribed (rows 1–151 = the sheets' data rows; the paper's column names, prefixed 4e / 4f) |
| `replay.py` | regenerates the four thickness columns with NumPy only, writes `compare.csv`, exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave |
| `compare.csv` | published, generated and difference for all 604 cells |
| `checks.py` | checks that need no generator (time axes, spreads, statements in the text) |
| `screen/` | inputs and saved `rngdetect screen` output for the columns that do not match |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "This work was supported by the National Research Foundation of Korea under NRF-2017M3D1A1039421 (Future Materials Discovery Program), 2021R1A2C3004978, and 2020R1A6A3A13073854."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
