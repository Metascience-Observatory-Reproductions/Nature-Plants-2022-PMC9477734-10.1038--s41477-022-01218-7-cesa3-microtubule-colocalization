# Reproducing data in "Tethering of cellulose synthase to microtubules dampens mechano-induced cytoskeletal organization in Arabidopsis pavement cells" with a random number generator

**Summary**

- 135 cells of the paper's Source Data equal the output of MATLAB's default random stream: the five Pearson-coefficient columns of Fig. 1f (109 cells, 0 h to 96 h) and the `pom2-8` column of Fig. 2g (26 cells). All 135 are reproduced at their printed four decimals.
- Each column is `round(a + b*randn(n,1), 4)` with round parameters (for example `0.32 + 0.10*randn(50,1)`). The five Fig. 1f columns are consecutive draws, 254 to 362 of `rng('default')`; the Fig. 2g column follows at draws 437 to 462.
- The paper presents these values as "Pearson’s co-localization coefficient with MTs" in "cotyledon cells" (Fig. 1 legend, panel f) and as "Pearson’s correlation coefficients" in wild type and *pom2-8* (Fig. 2 legend, panel g). It does not say they were simulated.
- Other columns in the same sheets (densities, curvature correlations, the Fig. 2g wild-type column) have 15 to 18 decimal digits and do not match this stream.
- The Fig. 2g wild-type column and the Fig. 1f 48 h column cover apparently the same 22 cells but hold different values (observation 7).

## Paper

René Schneider, David W. Ehrhardt, Elliot M. Meyerowitz, Arun Sampathkumar. "Tethering of cellulose synthase to microtubules dampens mechano-induced cytoskeletal organization in Arabidopsis pavement cells." *Nature Plants* 8(9): 1064-1073 (2022). [doi:10.1038/s41477-022-01218-7](https://doi.org/10.1038/s41477-022-01218-7) · [Europe PMC](https://europepmc.org/article/PMC/PMC9477734).

## Dataset

The article's Source Data are two workbooks, `41477_2022_1218_MOESM9_ESM.xlsx` (sheet `Figure 1`) and `41477_2022_1218_MOESM10_ESM.xlsx` (sheet `Figure 2`). The columns reproduced here are:

- **Fig. 1f**, sheet `Figure 1`, block headed `CESA3 Pearson' coefficent`, one column per time point: `0h` Q4:Q17, `24h` R4:R53, `48h` S4:S25, `72h` T4:T14, `96h` U4:U15. The Fig. 1 legend describes panel f as "Pearson’s co-localization coefficient with MTs" measured "in cotyledon cells at different time points", with the number of cells in brackets.
- **Fig. 2g**, sheet `Figure 2`, block headed `Pearson's correlation coeff.`, column `pom2-8` L4:L29. The Fig. 2 legend describes panel g as "Co-localization of CESA3 and MTs as measured by Pearson’s correlation coefficients".

The Results use them for two conclusions: at 48 hpd "co-localization with MTs increased threefold", and "CSCs to have a significantly reduced co-localization with MTs in PCs" (Fig. 2g). The Methods (Image analysis) say the images were compared with the co-localization plugin JaCoP, "outputting Pearson’s and Mander’s coefficients". The Data availability statement says "The imaging datasets that serve as the basis for the figures in this paper can be obtained on Zenodo" and "Source data are provided with this paper." The only mention of randomness near these values is "Pearson’s coefficients were tested for significance (P < 0.001) using the Costes’ randomization option in JaCoP" (Methods, Image analysis). We found no statement that any value was simulated.

## Finding

```matlab
rng('default')                                   % the same stream as rng(0)
randn(253,1);                                    % draws 1-253: not found in any published column
fig1f_0h   = round(0.20 + 0.08*randn(14,1), 4);  % Q4:Q17
fig1f_24h  = round(0.32 + 0.10*randn(50,1), 4);  % R4:R53
fig1f_48h  = round(0.63 + 0.02*randn(22,1), 4);  % S4:S25
fig1f_72h  = round(0.60 + 0.02*randn(11,1), 4);  % T4:T14
fig1f_96h  = round(0.41 + 0.07*randn(12,1), 4);  % U4:U15
randn(74,1);                                     % draws 363-436: not found in any published column
fig2g_pom2 = round(0.39 + 0.07*randn(26,1), 4);  % L4:L29
```

- Each column is a normal draw with a round mean and standard deviation, printed to four decimals.
- The five Fig. 1f columns are one uninterrupted run of 109 draws, with generating means 0.20, 0.32, 0.63, 0.60 and 0.41.
- The `72h` column (11 cells) is a block the screening tool did not list. It sits between the `48h` and `96h` blocks, and the recipe above reproduces it.

Run `python replay.py` (NumPy only). It prints, ending with:

```
135 of 135 claimed cells reproduced exactly at their printed precision (4 decimals)
```

`octave --no-gui --quiet replay.m` prints the same last line. `compare.csv` lists every cell with its published value, the generator's exact output and the difference.

## Published vs generated values

Generated values are shown rounded to the printed four decimals; `compare.csv` holds the exact outputs and differences (all below 5e-5).

<table>
<tr><th rowspan="3">row in column</th><th colspan="10">Fig. 1f, CESA3 Pearson' coefficent (sheet 'Figure 1')</th><th colspan="2">Fig. 2g, Pearson's correlation coeff. (sheet 'Figure 2')</th></tr>
<tr><th colspan="2">0h</th><th colspan="2">24h</th><th colspan="2">48h</th><th colspan="2">72h</th><th colspan="2">96h</th><th colspan="2">pom2-8</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>0.2341</td><td>0.2341</td><td>0.1987</td><td>0.1987</td><td>0.6223</td><td>0.6223</td><td>0.6088</td><td>0.6088</td><td>0.4717</td><td>0.4717</td><td>0.2891</td><td>0.2891</td></tr>
<tr><td>2</td><td>0.1702</td><td>0.1702</td><td>0.3266</td><td>0.3266</td><td>0.643</td><td>0.6430</td><td>0.572</td><td>0.5720</td><td>0.4326</td><td>0.4326</td><td>0.4181</td><td>0.4181</td></tr>
<tr><td>3</td><td>0.1811</td><td>0.1811</td><td>0.3852</td><td>0.3852</td><td>0.6465</td><td>0.6465</td><td>0.5949</td><td>0.5949</td><td>0.3551</td><td>0.3551</td><td>0.4929</td><td>0.4929</td></tr>
<tr><td>4</td><td>0.3619</td><td>0.3619</td><td>0.3527</td><td>0.3527</td><td>0.6097</td><td>0.6097</td><td>0.6033</td><td>0.6033</td><td>0.2836</td><td>0.2836</td><td>0.3671</td><td>0.3671</td></tr>
<tr><td>5</td><td>0.0193</td><td>0.0193</td><td>0.4283</td><td>0.4283</td><td>0.6206</td><td>0.6206</td><td>0.615</td><td>0.6150</td><td>0.5401</td><td>0.5401</td><td>0.4469</td><td>0.4469</td></tr>
<tr><td colspan="13">&hellip;</td></tr>
<tr><td>last</td><td>0.2377</td><td>0.2377</td><td>0.1929</td><td>0.1929</td><td>0.5801</td><td>0.5801</td><td>0.6017</td><td>0.6017</td><td>0.4013</td><td>0.4013</td><td>0.5166</td><td>0.5166</td></tr>
</table>

Cells (sheet address) of the first row: 0h Q4, 24h R4, 48h S4, 72h T4, 96h U4, pom2-8 L4; of the last row: 0h Q17, 24h R53, 48h S25, 72h T14, 96h U15, pom2-8 L29.

## Supporting observations (`python checks.py`)

1. **One program, in order.** The five Fig. 1f blocks start at draws 253, 267, 317, 339 and 350 (0-based) with no gap. The Fig. 2g block starts at 436, after a gap of 74 draws.
2. **Round parameters.** An unconstrained least-squares fit of each column to its window gives a = 0.20001, 0.32000, 0.63000, 0.60000, 0.41001, 0.39001 and b = 0.08000, 0.10000, 0.02000, 0.02001, 0.07000, 0.06999, so the parameters are 0.20/0.08, 0.32/0.10, 0.63/0.02, 0.60/0.02, 0.41/0.07 and 0.39/0.07.
3. **Precision.** The reproduced columns have at most four decimals. The Fig. 1e densities, the Fig. 1i/2i curvature correlations and the Fig. 2g wild-type Pearson column in the same sheets have 15 to 18 decimal digits.
4. **Summary rows agree with the cells.** The 95% confidence limits typed under Fig. 1f match a recomputation from the cells in 4 of 5 columns. At 48 h they differ by one unit of the last printed digit (stated 0.62 to 0.64, recomputed 0.616 to 0.635). The Fig. 2g `pom2-8` mean, SD and N (0.391, 0.071, 26) match; its stated limits 0.362 to 0.421 differ from the recomputed 0.363 to 0.420 by one unit.
5. **Sample sizes.** Each Fig. 1f column has the same number of cells as the Fig. 1e density column of the same time point (14, 50, 22, 11, 12).
6. **A stated p-value does not follow from the cells.** The sheet gives p < 0.001 for 72 h against 48 h. A Welch test on the sheet's cells gives p = 0.0021, and Student's test p = 0.0048. The other stated p-values (< 0.0001) are consistent. For the density columns the sheet's 72 h p of 0.2684 compares with Welch 0.2720, Student 0.2844.
7. **The same 22 wild-type cells have two different Pearson columns.** The Fig. 2i wild-type curvature correlations equal Fig. 1i rows 65 to 86 (48 hpd) cell by cell. The Fig. 1f 48 h column (reproduced here; mean 0.6253, SD 0.0218) and the Fig. 2g wild-type column (not reproduced; mean 0.6274, SD 0.0193) are therefore two Pearson columns for apparently the same 22 cells. Row by row they correlate at r = -0.40, and differ by up to 0.063. The row order of the Pearson columns may not follow the cell order, so this is a prompt for a check.
8. **Other workbooks.** `window_search.py` searched every run of 10 or more numeric cells in the paper's eight Source Data workbooks (supplementary files 9 to 16) for windows of the same stream. It found only the six windows above (`screen/window_search.txt`). One chance window (Fig. 3, column H, correlation 0.995) has a residual of 0.37 against a spread of 0.63. A CPU `rngdetect screen` of workbooks 11 to 16 (`screen/`) listed no hit in workbooks 12 to 16; the run on workbook 11 (1,955 sequences) stopped at its 600 s time limit with no hit, so it is only partly screened.
9. **Size of the differences.** The largest |published − generated| over the 135 cells is 4.98e-05; half a printed step is 5e-05.

## Not explained

- **Draws 1-253 and 363-436** (0-based 0-252 and 362-435) lie before and between the reproduced blocks. No published column of the eight workbooks matches them.
- **Fig. 2g wild-type column** (K4:K25, 22 cells, full precision): no window of the first 8,000 draws is correlated with it above 0.995 (`window_search.py`).
- **Other columns** (speeds, densities, anisotropy, curvature correlations) do not match the stream.
- **How the values entered the sheet** is not established. Possible explanations include a placeholder or mock-up column left in the Source Data, values generated to illustrate a plot layout, or an undisclosed analysis step. The README cannot tell these apart.
- **Stated p < 0.001** for 72 h vs 48 h (observation 6) is not explained.

## Open checks

- Compare the cells with the JaCoP output tables in the authors' Zenodo record (10.5281/zenodo.6660991), which this repository did not download.
- Compare the printed Fig. 1f and Fig. 2g panels (bracketed cell counts) with the sheets' N.
- Workbook 11 (Fig. 3 source data) was not fully screened by `rngdetect` (time limit); rerun it with a longer limit.
- An earlier version (preprint, thesis) of the work was not found; a search of Europe PMC preprints under the senior author's name returned no matching title.

## Technical notes

- MATLAB's `randn` is a 256-layer Marsaglia-Tsang ziggurat on the Mersenne Twister (seed 5489 for `rng('default')`). `replay.py` rebuilds it from NumPy's raw 32-bit words: two words per attempt, a wedge test and a tail algorithm that consume further words. Draws are numbered from 0 in `replay.py` and `compare.csv` (`stream_index`) and from 1 in the MATLAB code above.
- In Octave, `replay.m` loads `mt19937_seed5489_state.txt` (624 words, then `1`) into `zig_randn_from_state.m`, because Octave's own `randn` is a different algorithm. In MATLAB it calls `rng('default')` and `randn`.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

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
| F1B1 | 41477_2022_1218_MOESM10_ESM.xlsx [Figure 2], column 'pom2-8' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 436–461 | — of 26 |
| F2B1 | 41477_2022_1218_MOESM9_ESM.xlsx [Figure 1], column '24h' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 267–316 | — of 50 |
| F2B2 | 41477_2022_1218_MOESM9_ESM.xlsx [Figure 1], column '48h' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 317–338 | — of 22 |
| F2B3 | 41477_2022_1218_MOESM9_ESM.xlsx [Figure 1], column 'CESA3 Pearson' coefficent' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 253–266 | — of 14 |
| F2B4 | 41477_2022_1218_MOESM9_ESM.xlsx [Figure 1], column '96h' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 350–361 | — of 12 |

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
| `PMC9477734-pearson-coefficients.csv` | transcribed cells (sheet, panel, column, cell address, published value, role) |
| `PMC9477734-stated-statistics.csv` | the summary cells typed into the sheets (CI, mean, SD, N, p) |
| `replay.py` | NumPy replay of MATLAB `randn`; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `compare.csv` | published, generated (exact) and difference for every reproduced cell |
| `checks.py` | the supporting observations above |
| `window_search.py`, `screen/` | search of all Source Data workbooks for further windows; saved output |
| `transcribe.py`, `readme_tables.py` | rebuild the CSVs from the workbooks; print the table above |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | not committed: the Source Data workbooks 11 to 16 downloaded from the PMC Open Access bucket |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

`window_search.py` needs `openpyxl` and the eight workbooks: supplementary files 9 and 10 from the article, and 11 to 16 from `https://pmc-oa-opendata.s3.amazonaws.com/PMC9477734.1/41477_2022_1218_MOESM<N>_ESM.xlsx`.

**Funding stated** (Funding; Acknowledgements). "Open access funding provided by Max Planck Society." "This work was supported by the project SHAPENET, 031L0177B, of the German Federal Ministry of Education and Research grants to A.S. R.S. acknowledges Deutsche Forschungsgemeinschaft grant 453188536. The Meyerowitz Laboratory was supported by the Howard Hughes Medical Institute."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
