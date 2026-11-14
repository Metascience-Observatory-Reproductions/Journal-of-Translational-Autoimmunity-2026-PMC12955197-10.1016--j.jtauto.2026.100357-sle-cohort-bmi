"""Regenerate the BMI_kg_m2 column of Supplementary Data (mmc2.xlsx, sheet DataEntry) of
Pang et al., J Transl Autoimmun 2026, from R's default random-number generator, and compare it
with the published values.

Recipe (the same in replay.R):
    set.seed(2026)
    bmi_hc  <- round(rnorm(30, mean = 22.5, sd = 2.2), 1)   # rows 1-30   (Group = 0, healthy controls)
    bmi_sle <- round(rnorm(60, mean = 24.0, sd = 4.8), 1)   # rows 31-90  (Group = 1, SLE patients)

Writes compare.csv (published, generated = the exact unrounded draw, diff = published - generated)
and exits non-zero unless every one of the 90 cells equals round(generated, 1).
Needs numpy only (rstream.py replicates R's generator).
"""
import csv
import sys
from pathlib import Path

import numpy as np

import rstream

HERE = Path(__file__).resolve().parent
SEED = 2026
BLOCKS = [("HC", 0, 30, 22.5, 2.2), ("SLE", 30, 60, 24.0, 4.8)]   # name, first row, n, mean, sd
TOL = 0.05 + 1e-9                                                   # half the printed step (0.1)

with open(HERE / "PMC12955197-sle-cohort-data.csv", newline="", encoding="utf-8") as f:
    data = list(csv.DictReader(f))
assert len(data) == 90

z = rstream.rnorm(SEED, 90)           # one stream: rows 1-30 use draws 1-30, rows 31-90 draws 31-90
gen = np.empty(90)
for name, first, n, mean, sd in BLOCKS:
    gen[first:first + n] = mean + sd * z[first:first + n]

out = [["sheet_row", "Patient_ID", "Group(0=HC;1=SLE)", "stream_position",
        "BMI_kg_m2_published", "BMI_kg_m2_generated", "BMI_kg_m2_diff"]]
ok = {b[0]: 0 for b in BLOCKS}
for i, r in enumerate(data):
    pub = float(r["BMI_kg_m2"])
    g = float(gen[i])
    d = pub - g
    name = "HC" if i < 30 else "SLE"
    if abs(d) <= TOL and round(g, 1) == pub:
        ok[name] += 1
    out.append([i + 2, r["Patient_ID"], r["Group(0=HC;1=SLE)"], i,
                r["BMI_kg_m2"], repr(g), "0" if d == 0 else f"{d:.2e}"])
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(out)

for name, first, n, mean, sd in BLOCKS:
    print(f"{name}: {ok[name]} of {n} BMI values reproduced (rnorm({n}, {mean}, {sd}), stream positions {first}-{first + n - 1})")
total = sum(ok.values())
print(f"\n{total} of 90 BMI values reproduced.")
sys.exit(0 if total == 90 else 1)
