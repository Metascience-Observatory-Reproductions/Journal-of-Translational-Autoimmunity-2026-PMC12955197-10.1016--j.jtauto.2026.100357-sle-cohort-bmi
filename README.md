# Reproducing data in "GRN and KLRB1 define a shared peripheral-blood transcriptomic signature linking SLE and IPF" with a random number generator

**Summary**

- All 90 values of the `BMI_kg_m2` column in the paper's supplementary workbook (`mmc2.xlsx`, sheet `DataEntry`; 30 healthy controls and 60 SLE patients) equal the output of R's default generator after `set.seed(2026)`: 90 of 90 cells reproduced at the printed precision (one decimal), in NumPy and in R.
- The recipe is two consecutive normal draws: `rnorm(30, 22.5, 2.2)` for the controls, then `rnorm(60, 24, 4.8)` for the patients, rounded to 0.1.
- The paper presents these values as BMI of the participants of a hospital validation cohort ("Clinical characteristics of the hospital validation cohort", Table 2). It does not say they were simulated. The BMI mean ± SD printed in Table 2 is the mean ± SD of exactly these 90 values.
- No other column of the sheet reproduces. The rest of the sheet is consistent with the paper's Table 2 and with its reported correlations, which therefore come from the same rows (see Supporting observations).

## Paper

Lijun Pang, Yunfei Li, Junjie Chen, Shuangshuang Shang, Ming Li, Chuanbing Huang. "GRN and KLRB1 define a shared peripheral-blood transcriptomic signature linking SLE and IPF". *Journal of Translational Autoimmunity* 12 (2026), article 100357.
DOI: [10.1016/j.jtauto.2026.100357](https://doi.org/10.1016/j.jtauto.2026.100357) · Europe PMC: [PMC12955197](https://europepmc.org/article/PMC/PMC12955197)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The values sit in "Multimedia component 2" (`mmc2.xlsx`), whose sheet `DataEntry` has one row per participant (rows 2-91: 30 healthy controls, then 60 SLE patients; 33 columns) and whose sheets `Table2_Summary` and `Codebook` describe it. The workbook's own README sheet describes `Table2_Summary` as Table 2 computed from `DataEntry`, ready for the manuscript. The paper's Table 2 is captioned "Clinical characteristics of the hospital validation cohort" and prints BMI (kg/m²) as 22.34 ± 2.41 (healthy controls) and 23.73 ± 4.52 (SLE). The Results (3.8) say:

> "The cohort comprised 60 patients with SLE and 30 age-/sex-matched healthy controls (HCs), with comparable age, sex distribution, and BMI."

Methods 2.10: "Participants were recruited between May 2025 and December 2025 through eligibility screening and voluntary written informed consent". Statistical analysis (2.15) ends "Analyses were performed in R." The Data availability statement reads "Data will be made available on request." Nothing in the Methods, captions, notes or data statement says that cohort values were simulated. The only sentence about seeds, "Random seeds were fixed to ensure reproducibility", is in the machine-learning section.

`PMC12955197-sle-cohort-data.csv` is a transcription of `DataEntry` rows 2-91, all 33 columns with the workbook's own headers (`transcribe.py` rebuilds it from `sources/mmc2.xlsx`); `table2.csv` is Table 2 from the article XML.

## Finding

The authors say they used R, and the stream is R's default Mersenne Twister, so the recipe is in R:

```r
set.seed(2026)
bmi_hc  <- round(rnorm(30, mean = 22.5, sd = 2.2), 1)   # DataEntry rows 2-31  (Group = 0)
bmi_sle <- round(rnorm(60, mean = 24.0, sd = 4.8), 1)   # DataEntry rows 32-91 (Group = 1)
```

- The 90 normal draws are consecutive and start at the first draw after `set.seed(2026)`: healthy controls use draws 0-29, patients draws 30-89, in sheet order. No draws are skipped or reordered.
- The generating means and SDs (22.5, 2.2; 24, 4.8) are round numbers; the realised values are 22.34 ± 2.41 and 23.73 ± 4.52.
- Largest difference between a published value and the exact draw: 0.0498 (a rounded value can differ by at most 0.05). 11 cells differ by more than 0.045.
- Only `BMI_kg_m2` was found (observation 8). The paper does not say the values were simulated.

Run `python replay.py` (NumPy only; `rstream.py` reimplements R's generator, including `rnorm`'s two-uniform inversion method). It prints:

```
HC: 30 of 30 BMI values reproduced (rnorm(30, 22.5, 2.2), stream positions 0-29)
SLE: 60 of 60 BMI values reproduced (rnorm(60, 24.0, 4.8), stream positions 30-89)

90 of 90 BMI values reproduced.
```

`Rscript replay.R` gives `90 of 90 BMI values reproduced in R.` and writes `compare_R.csv`; its draws agree with the NumPy ones to 4e-15.

## Published vs generated values

<table>
<tr><th colspan="4">row</th><th colspan="3">BMI_kg_m2 (kg/m²)</th></tr>
<tr><th>sheet row</th><th>Patient_ID</th><th>Group(0=HC;1=SLE)</th><th>stream position</th><th>published</th><th>generated (as printed)</th><th>generated (exact, 6 d.p.)</th></tr>
<tr><td colspan="7"><i>Block 1: healthy controls, 22.5 + 2.2 × z</i></td></tr>
<tr><td>2</td><td>1974323007</td><td>0</td><td>0</td><td>23.6</td><td>23.6</td><td>23.645296</td></tr>
<tr><td>3</td><td>586959127</td><td>0</td><td>1</td><td>20.1</td><td>20.1</td><td>20.124680</td></tr>
<tr><td>4</td><td>309886004</td><td>0</td><td>2</td><td>22.8</td><td>22.8</td><td>22.806324</td></tr>
<tr><td>5</td><td>435384002</td><td>0</td><td>3</td><td>22.3</td><td>22.3</td><td>22.313553</td></tr>
<tr><td>6</td><td>300770005</td><td>0</td><td>4</td><td>21</td><td>21.0</td><td>21.033393</td></tr>
<tr><td colspan="7"><i>… 20 more rows in compare.csv …</i></td></tr>
<tr><td>27</td><td>269879228</td><td>0</td><td>25</td><td>26.7</td><td>26.7</td><td>26.697784</td></tr>
<tr><td>28</td><td>522881165</td><td>0</td><td>26</td><td>26.3</td><td>26.3</td><td>26.308078</td></tr>
<tr><td>29</td><td>1793425029</td><td>0</td><td>27</td><td>22.6</td><td>22.6</td><td>22.627921</td></tr>
<tr><td>30</td><td>1967520009</td><td>0</td><td>28</td><td>23.9</td><td>23.9</td><td>23.919722</td></tr>
<tr><td>31</td><td>366120002</td><td>0</td><td>29</td><td>26.3</td><td>26.3</td><td>26.296384</td></tr>
<tr><td colspan="7"><i>Block 2: SLE patients, 24 + 4.8 × z</i></td></tr>
<tr><td>32</td><td>370089001</td><td>1</td><td>30</td><td>21.5</td><td>21.5</td><td>21.460959</td></tr>
<tr><td>33</td><td>317604002</td><td>1</td><td>31</td><td>24.8</td><td>24.8</td><td>24.798682</td></tr>
<tr><td>34</td><td>300770004</td><td>1</td><td>32</td><td>22.8</td><td>22.8</td><td>22.777327</td></tr>
<tr><td>35</td><td>324910002</td><td>1</td><td>33</td><td>25.6</td><td>25.6</td><td>25.597355</td></tr>
<tr><td>36</td><td>41382600f</td><td>1</td><td>34</td><td>24.9</td><td>24.9</td><td>24.875678</td></tr>
<tr><td colspan="7"><i>… 50 more rows in compare.csv …</i></td></tr>
<tr><td>87</td><td>458819002</td><td>1</td><td>85</td><td>28.1</td><td>28.1</td><td>28.076127</td></tr>
<tr><td>88</td><td>373761003</td><td>1</td><td>86</td><td>23.9</td><td>23.9</td><td>23.946736</td></tr>
<tr><td>89</td><td>300770006</td><td>1</td><td>87</td><td>20.4</td><td>20.4</td><td>20.350494</td></tr>
<tr><td>90</td><td>166999003</td><td>1</td><td>88</td><td>29.6</td><td>29.6</td><td>29.643836</td></tr>
<tr><td>91</td><td>430556005</td><td>1</td><td>89</td><td>35.6</td><td>35.6</td><td>35.589359</td></tr>
</table>

All 90 rows, with `published`, `generated` (exact) and `diff`, are in `compare.csv`.

## Supporting observations (`python checks.py`)

1. **Rounding margin.** If the 30 control values were independent draws from N(22.5, 2.2), the chance that every one prints as the published value is about 10^-59.8; for the 60 patient values from N(24, 4.8) about 10^-136.2.
2. **Table 2 comes from this sheet.** Recomputing from the 90 rows reproduces the printed text of 34 of the 35 data rows of Table 2 in both columns (medians and quartiles, means ± SD, counts and percentages, including the GC type and dose rows); the 35th, "Anti-dsDNA positive (≥1)", is the sum of three categories that were checked.
3. **P-values.** Welch t-test for BMI gives 0.0606 (printed 0.061); Mann-Whitney for age 0.540 (printed 0.540); Fisher for sex 1.000 (printed 1.000). WBC and ESR give p far below 0.001.
4. **The text's Spearman results come from the same rows.** Serum GRN against SLEDAI, C3, C4, WBC, ESR and hs-CRP within SLE (n = 60): ρ = 0.719, −0.652, −0.547, −0.455, 0.566, 0.489, all as printed; P = 2.45e-06 (ESR) and 7.40e-05 (hs-CRP) as printed; the SLEDAI BH-FDR 5.99e-10 equals 6 × its P value.
5. **Row order in the SLE block.** Serum GRN is in non-decreasing order down all 60 SLE rows (0 decreases in 59 steps), while the 30 control rows are not ordered (16 decreases in 29 steps). The rank correlation of row position with SLEDAI, ESR, hs-CRP, C3, C4 and WBC is almost the same as that of GRN with them (for example SLEDAI +0.720 vs +0.719, C3 −0.652 vs −0.652), and nearly zero for BMI (+0.062) and age (−0.067). BMI is not ordered by GRN, consistent with its being drawn in sheet order.
6. **Precision.** The control rows hold laboratory values with 5-6 decimals (for example WBC 5.276538, ESR 11.71703); the SLE rows hold 1-2 decimals (WBC 3.49, ESR 23.7). Control serum GRN has only 18 distinct values among 30 participants (14.256765 appears 6 times, 15.257525 4 times) and every control value is a multiple of 0.000005.
7. **Patient_ID and Include.** 89 distinct IDs in 90 rows (269879228 at sheet rows 27 and 51), one non-numeric ID (`41382600f`, row 36). `Include` is numbered 1-30 and 1-60; sheet rows 92-201 hold only 99 cells reading `Yes` in that column.
8. **Other columns screened.** The control columns (age, BMI, WBC, ESR, hs-CRP, C3, C4, GRN) and the SLE columns (those plus disease duration, SLEDAI, GC dose, prednisone-equivalent dose) were screened against every generator and seed of the main index (CPU `rngdetect screen`, output in `screen/`). The only hits were the two BMI blocks.

## Not explained

- **Every other column of `DataEntry`** (age, the laboratory values, GRN, SLEDAI, disease duration, doses, and the 0/1 and categorical columns) does not reproduce from any indexed generator and seed (observation 8; the 0/1 and categorical columns were not part of that extra screen, but the screen of the original workbook, 117 sequences, filed only the two BMI blocks). The precision contrast (observation 6), the ordering by GRN (observation 5) and the 18 distinct control GRN values are unexplained. Possible sources include measurement, later transformation or editing, a procedure outside the screened index, or another seed; this repository cannot tell.
- **Patient_ID irregularities and the leftover `Yes` cells** (observation 7).
- **Recruitment dates.** Methods 2.10 says participants were recruited "between May 2025 and December 2025"; the Ethics statement says "Participants were prospectively recruited between March 2025 and September 2025". This does not bear on the numerical match.

## Open checks

- No earlier version of this work (dissertation, preprint) was searched for.
- The RT-qPCR data behind Fig. 8 (and the individual values plotted) are not in the supplementary files (`mmc1.docx` is a primer table and `mmc3.xlsx` a table describing the public cohorts); whether the plotted values come from `DataEntry` could not be checked.
- The raw instrument records for BMI, laboratory values and ELISA, and the ethics committee file (approval No. 2024AH-08), are not available here.

## Technical notes

- R's default generator is a 32-bit Mersenne Twister whose state is initialised by scrambling the seed with a linear congruential generator (`rstream.py`).
- `rnorm` uses R's default inversion method: two 32-bit uniforms per normal, `u = floor(2^27 * u1) + u2`, then the normal quantile of `u / 2^27`. A normal "stream position" k therefore uses uniform words 2k and 2k+1. In the index this stream is `r_mt:normal:even` with seed 2026 and no word offset.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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
| F1B1 | mmc2.xlsx [DataEntry], column 'BMI_kg_m2' | — (R's generator) | R: `set.seed(2026)`, then `rnorm(90, 24, 4.8)` | 30–89 | 60 of 60 |
| F1B2 | mmc2.xlsx [DataEntry], column 'BMI_kg_m2' | — (R's generator) | R: `set.seed(2026)`, then `rnorm(30, 22.5, 2.2)` | 0–29 | 30 of 30 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py` and `replay.R`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `PMC12955197-sle-cohort-data.csv` | `mmc2.xlsx` sheet `DataEntry`, 90 participants, all 33 columns, transcribed |
| `table2.csv` | Table 2 of the article, transcribed from the XML |
| `replay.py`, `rstream.py` | NumPy-only regeneration of `BMI_kg_m2` (R's generator reimplemented); writes `compare.csv` |
| `replay.R` | the same recipe in base R; writes `compare_R.csv` |
| `compare.csv`, `compare_R.csv` | published, generated and diff for the 90 BMI cells |
| `checks.py` | recomputation of Table 2, p-values, correlations and the other observations |
| `transcribe.py` | rebuilds the two CSVs from `sources/` |
| `screen/` | inputs and saved output of `rngdetect screen` on the other columns |
| `requirements.txt`, `.gitignore` | dependencies; `sources/` is not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.R`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py && Rscript replay.R
```

**Funding stated** (Funding). "This work was supported by the 10.13039/501100001809 National Natural Science Foundation of China (grant No. 82574970 ); the Anhui Provincial Clinical Medical Research and Translational Program (grant No. 202304295107020115); the Special Project of the Institute of Xin’an Medicine and Modernization of Traditional Chinese Medicine, Institute of Big Health, 10.13039/501100009004 Anhui University of Chinese Medicine (grant No. 2023CXMMTCM015); the 2024 Key Scientific Research Project of Higher Education Institutions in Anhui Province (grant No. 2024AH050957); and the 2024 Scientific Research Project of the Anhui Provincial Health Commission (grant No. 2024Aa30428)."
