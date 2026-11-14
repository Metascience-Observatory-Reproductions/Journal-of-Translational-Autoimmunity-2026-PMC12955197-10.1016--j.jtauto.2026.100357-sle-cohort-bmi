"""Transcribe the published values into CSV (needs openpyxl and the files in sources/).

  PMC12955197-sle-cohort-data.csv  <- mmc2.xlsx, sheet DataEntry, rows 2-91 (the 90 participants), all 33 columns
  table2.csv                       <- Table 2 of the article XML, one row per printed row

Cells are copied as stored in the workbook (text 'NA' stays 'NA'; numbers are written with
Python's shortest repr). The sheet has more rows below row 91 that hold only the word 'Yes' in
the 'Include' column; they are not copied (see checks.py, check 12).
"""
import csv
import html
import re
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
ws = openpyxl.load_workbook(HERE / "sources" / "mmc2.xlsx", data_only=True)["DataEntry"]
rows = list(ws.iter_rows(values_only=True))
header = [h for h in rows[0] if h is not None]
data = [r[: len(header)] for r in rows[1:] if r[1] is not None]
assert len(header) == 33 and len(data) == 90, (len(header), len(data))
with open(HERE / "PMC12955197-sle-cohort-data.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(header)
    for r in data:
        w.writerow(["" if v is None else v for v in r])

xml = (HERE / "sources" / "10.1016--j.jtauto.2026.100357.xml").read_text(encoding="utf-8")
tw = re.search(r'<table-wrap[^>]*id="tbl2".*?</table-wrap>', xml, re.S).group(0)
out = []
for tr in re.findall(r"<tr.*?</tr>", tw, re.S):
    cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()
             for c in re.findall(r"<t[dh].*?</t[dh]>", tr, re.S)]
    if len(cells) == 4:
        out.append(cells)
with open(HERE / "table2.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerows(out)
print(len(data), "participants,", len(out), "Table 2 rows")
