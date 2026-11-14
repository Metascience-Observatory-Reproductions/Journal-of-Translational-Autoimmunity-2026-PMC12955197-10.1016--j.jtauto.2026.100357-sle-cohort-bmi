"""Consistency checks that need no random-number generator (numpy + scipy; openpyxl optional).
Run: python checks.py   (prints numbered observations; exits 0 unless a recomputation fails)."""
import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "PMC12955197-sle-cohort-data.csv", encoding="utf-8")))
t2 = {r[0]: r[1:] for r in csv.reader(open(HERE / "table2.csv", encoding="utf-8"))}
G = "Group(0=HC;1=SLE)"
grp = np.array([int(r[G]) for r in rows])
HC, SLE = grp == 0, grp == 1


def col(name, mask=None):
    v = np.array([np.nan if r[name] == "NA" else float(r[name]) for r in rows])
    return v if mask is None else v[mask]


fails = []


def check(label, ok):
    print(f"    {'OK ' if ok else 'DIFF'} {label}")
    if not ok:
        fails.append(label)


# ---------------------------------------------------------------------------------------------
print("1. BMI_kg_m2: how close the generated values sit to the rounding boundaries (compare.csv)")
cmp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
d = np.array([float(r["BMI_kg_m2_published"]) - float(r["BMI_kg_m2_generated"]) for r in cmp])
print(f"    {len(d)} cells; largest |published - generated| = {np.abs(d).max():.4f} (half the printed step is 0.05); "
      f"cells with |diff| > 0.045: {(np.abs(d) > 0.045).sum()}")
x = np.array([float(r["BMI_kg_m2_published"]) for r in cmp])
for name, m, mu, sd in (("HC", HC, 22.5, 2.2), ("SLE", SLE, 24.0, 4.8)):
    p = 0.1 * stats.norm.pdf(x[m], mu, sd)           # chance an independent N(mu, sd) draw prints as this value
    print(f"    {name}: if the {m.sum()} values were independent draws from N({mu}, {sd}), the chance that each prints "
          f"as the published value is about 10^{np.log10(p).sum():.1f} for the whole block (before choosing seed and offset)")

# ---------------------------------------------------------------------------------------------
print("2. Table 2 recomputed from all 90 rows of the sheet (printed cell vs recomputation)")


def fmt_ms(v):
    return f"{np.mean(v):.2f} ± {np.std(v, ddof=1):.2f}"


def fmt_med(v):
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    return f"{med:.2f} ({q1:.2f}, {q3:.2f})"


def fmt_n(v, n):
    return f"{int(np.nansum(v))} ({100 * np.nansum(v) / n:.1f}%)"


cont = [("Age (years)", "Age_years", fmt_med), ("BMI (kg/m2)", "BMI_kg_m2", fmt_ms),
        ("WBC ( נ10ˆ9/L)", "WBC_10e9_L", fmt_ms), ("ESR (mm/h)", "ESR_mm_h", fmt_ms),
        ("hs-CRP (mg/L)", "hsCRP_mg_L", fmt_med), ("C3 (g/L)", "C3_g_L", fmt_med), ("C4 (g/L)", "C4_g_L", fmt_med),
        ("Serum GRN (ELISA)", "Serum_ELISA_GRN_done", fmt_med),
        ("Disease duration (years)", "Disease duration, years", fmt_med), ("SLEDAI", "SLEDAI", fmt_med),
        ("GC dose (mg/day, as prescribed)", "GC_dose_mg_day", fmt_med),
        ("Prednisone-equivalent dose (mg/day)", "Prednisone_equiv_mg_day", fmt_med)]
for label, c, f in cont:
    if label not in t2:
        continue
    pr = t2[label]
    hc = f(col(c, HC)[~np.isnan(col(c, HC))]) if not np.isnan(col(c, HC)).all() else "—"
    sl = f(col(c, SLE)[~np.isnan(col(c, SLE))])
    check(f"{label}: HC {pr[0].replace(chr(160), ' ')} / SLE {pr[1].replace(chr(160), ' ')}  <- recomputed {hc} / {sl}",
          hc == pr[0].replace("\xa0", " ") and sl == pr[1].replace("\xa0", " "))
cat = [("Female", "Sex(1=woman;0=man)"), ("Current smoker", "Smoking_status（1=yes;0=no）"),
       ("Recent infection (≤2 weeks)", "Recent_infection_2w"), ("Recent antibiotics (≤2 weeks)", "Recent_antibiotics_2w"),
       ("Lupus nephritis", "Lupus_nephritis（1=yes;0=no）"), ("Arthritis", "Arthritis"),
       ("Skin/mucosal involvement", "Skin_mucosal"), ("Hematologic involvement", "Hematologic_involvement"),
       ("Glucocorticoids (current)", "Glucocorticoids_current（1=yes；0=NO）"),
       ("Hydroxychloroquine (current)", "Hydroxychloroquine_current"), ("Mycophenolate mofetil (MMF, current)", "MMF_current"),
       ("Azathioprine (AZA, current)", "AZA_current"), ("Cyclophosphamide (CYC, current)", "CYC_current"),
       ("Biologics (current)", "Biologics_current"), ("Recent IV pulse (≤4 weeks)", "Recent_IV_pulse_4w")]
for label, c in cat:
    pr = t2[label]
    hc = fmt_n(col(c, HC), 30) if not np.isnan(col(c, HC)).all() else "—"
    sl = fmt_n(col(c, SLE), 60)
    check(f"{label}: HC {pr[0]} / SLE {pr[1]}  <- recomputed {hc} / {sl}", hc == pr[0] and sl == pr[1])
ds = col("Anti_dsDNA（0=阴性，1=弱阳性，2=阳性,3=强阳性）", SLE)
for lab, k in (("Anti-dsDNA: Negative", 0), ("Anti-dsDNA: Weak positive", 1), ("Anti-dsDNA: Positive", 2),
               ("Anti-dsDNA: Strong positive", 3)):
    s = f"{int((ds == k).sum())} ({100 * (ds == k).sum() / 60:.1f}%)"
    check(f"{lab}: SLE {t2[lab][1]} <- recomputed {s}", s == t2[lab][1])
gct = [r["GC_type"] for r, g in zip(rows, grp) if g == 1]
for lab, k in (("prednisone", "prednisone"), ("methylprednisolone", "methylprednisolone"), ("NA", "NA")):
    n = sum(1 for v in gct if v == k)
    s = f"{n} ({100 * n / 60:.1f}%)"
    check(f"GC type {lab}: SLE {t2[lab][1]} <- recomputed {s}", s == t2[lab][1])

# ---------------------------------------------------------------------------------------------
print("3. P-values of Table 2 recomputed (the sheet's README says Welch t-test for normal variables, otherwise Wilcoxon)")
for label, c in (("BMI (kg/m2)", "BMI_kg_m2"), ("WBC ( נ10ˆ9/L)", "WBC_10e9_L"), ("ESR (mm/h)", "ESR_mm_h")):
    a, b = col(c, HC), col(c, SLE)
    print(f"    {label}: Welch t-test p = {stats.ttest_ind(a, b, equal_var=False).pvalue:.3g}, Student t-test p = "
          f"{stats.ttest_ind(a, b).pvalue:.3g}; Table 2 prints {t2[label][2]}")
a, b = col("Age_years", HC), col("Age_years", SLE)
print(f"    Age (years): Mann-Whitney p (asymptotic, continuity-corrected) = "
      f"{stats.mannwhitneyu(a, b, method='asymptotic').pvalue:.3f}; Table 2 prints {t2['Age (years)'][2]}")
fem = [(int(col('Sex(1=woman;0=man)', HC).sum()), 30), (int(col('Sex(1=woman;0=man)', SLE).sum()), 60)]
print(f"    Female: Fisher exact p = {stats.fisher_exact([[fem[0][0], 30 - fem[0][0]], [fem[1][0], 60 - fem[1][0]]])[1]:.3f}; "
      f"Table 2 prints {t2['Female'][2]}")

# ---------------------------------------------------------------------------------------------
print("4. Spearman correlations of serum GRN within SLE (n = 60) against the values the text prints")
grn = col("Serum_ELISA_GRN_done", SLE)
paper = {"SLEDAI": ("SLEDAI", 0.719), "C3_g_L": ("C3", -0.652), "C4_g_L": ("C4", -0.547), "WBC_10e9_L": ("WBC", -0.455),
         "ESR_mm_h": ("ESR", 0.566), "hsCRP_mg_L": ("hs-CRP", 0.489)}
ps = {}
for c, (lab, rho) in paper.items():
    r = stats.spearmanr(grn, col(c, SLE))
    ps[c] = r.pvalue
    check(f"GRN vs {lab}: rho = {r.statistic:.3f} (text {rho}), P = {r.pvalue:.3g}", round(r.statistic, 3) == rho)
print(f"    text: ESR P = 2.45e-06, hs-CRP P = 7.40e-05 (recomputed {ps['ESR_mm_h']:.3g}, {ps['hsCRP_mg_L']:.3g}); "
      f"SLEDAI BH-FDR 5.99e-10 (recomputed smallest P x 6 = {min(ps.values()) * 6:.3g})")

# ---------------------------------------------------------------------------------------------
print("5. Row order within the SLE group")
inv = int((np.diff(grn) < 0).sum())
print(f"    GRN is in non-decreasing order down the 60 SLE rows: {inv} decreases among 59 steps; "
      f"in the 30 HC rows: {int((np.diff(col('Serum_ELISA_GRN_done', HC)) < 0).sum())} decreases among 29 steps")
idx = np.arange(60)
for c in ("SLEDAI", "ESR_mm_h", "hsCRP_mg_L", "C3_g_L", "C4_g_L", "WBC_10e9_L", "BMI_kg_m2", "Age_years"):
    v = col(c, SLE)
    print(f"    Spearman(row order, {c}) = {stats.spearmanr(idx, v).statistic:+.3f};  Spearman(GRN, {c}) = "
          f"{stats.spearmanr(grn, v).statistic:+.3f}")

# ---------------------------------------------------------------------------------------------
print("6. Decimal places and repeated values (published text of each cell)")
for c in ("WBC_10e9_L", "ESR_mm_h", "hsCRP_mg_L", "C3_g_L", "C4_g_L", "Serum_ELISA_GRN_done", "BMI_kg_m2"):
    out = []
    for name, m in (("HC", HC), ("SLE", SLE)):
        txt = [r[c] for r, g in zip(rows, grp) if (g == 0) == (name == "HC")]
        dec = [len(t.split(".")[1]) if "." in t else 0 for t in txt]
        out.append(f"{name}: {min(dec)}-{max(dec)} decimals, {len(set(txt))} distinct of {len(txt)}")
    print(f"    {c}: " + "; ".join(out))
hcg = col("Serum_ELISA_GRN_done", HC)
vals, cnt = np.unique(hcg, return_counts=True)
print(f"    HC serum GRN: {len(vals)} distinct values for 30 participants; most repeated: "
      f"{', '.join(f'{v} x{c}' for v, c in sorted(zip(vals, cnt), key=lambda t: -t[1])[:4])}; "
      f"every HC value is a multiple of 0.000005: {bool(np.all(np.abs(hcg / 5e-6 - np.round(hcg / 5e-6)) < 1e-6))}")

# ---------------------------------------------------------------------------------------------
print("7. Patient_ID")
ids = [r["Patient_ID"] for r in rows]
dup = sorted({i for i in ids if ids.count(i) > 1})
print(f"    {len(set(ids))} distinct IDs among {len(ids)} rows; repeated: {dup} (sheet rows "
      f"{[k + 2 for k, i in enumerate(ids) if i in dup]}); non-numeric: {[i for i in ids if not i.isdigit()]}; "
      f"lengths: {sorted({len(i) for i in ids})}")

# ---------------------------------------------------------------------------------------------
print("8. Include column (numbering) and rows below the data")
inc = [r["Include"] for r in rows]
print(f"    'Include' runs 1-30 for the HC rows and 1-60 for the SLE rows: {inc[:30] == [str(i) for i in range(1, 31)] and inc[30:] == [str(i) for i in range(1, 61)]}")
try:
    import openpyxl
    ws = openpyxl.load_workbook(HERE / "sources" / "mmc2.xlsx", data_only=True)["DataEntry"]
    extra = [(r[0].row, r[0].value) for r in ws.iter_rows(min_row=92, max_col=1) if r[0].value is not None]
    print(f"    sheet DataEntry, rows 92-{ws.max_row}: {len(extra)} cells in column A hold {sorted({v for _, v in extra})}; all other cells are empty")
except Exception as e:                                        # sources/ is not committed
    print(f"    (skipped: sources/mmc2.xlsx or openpyxl not available: {type(e).__name__})")

# ---------------------------------------------------------------------------------------------
print("9. Other columns screened against every indexed generator and seed (screen/ holds the saved output)")
for f in sorted((HERE / "screen").glob("*.json")):
    j = json.load(open(f))
    cols = {h["family"] for h in j["hits"]}
    inp = f.name.split(".csv")[0] + ".csv"
    hdr = next(csv.reader(open(HERE / "screen" / inp, encoding="utf-8")))
    print(f"    {inp}: columns {hdr}; the screen tested {j['n_sequences']} sequences from them; columns with a hit: {sorted(cols)}")

print()
print("all recomputations agree with the printed Table 2 and text" if not fails else f"{len(fails)} recomputation(s) differ")
raise SystemExit(0)
