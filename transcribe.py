"""Transcribe the published cells used in this repository from the two source-data workbooks of
Schneider, Ehrhardt, Meyerowitz & Sampathkumar, Nature Plants 8, 1064-1073 (2022).

    python transcribe.py <MOESM9_ESM.xlsx> <MOESM10_ESM.xlsx>

(the files are the paper's Source Data for Fig. 1 and Fig. 2, supplementary files 9 and 10; they
are open access with the article).  Needs openpyxl.  Writes
  PMC9477734-pearson-coefficients.csv   every cell of the columns used, with its sheet cell address
  PMC9477734-stated-statistics.csv      the summary cells typed into the sheets (CI, N, p, mean, SD)
Values are written exactly as stored in the workbook (repr of the number).  The committed CSVs are
the output of this script; replay.py and checks.py read only the CSVs.
"""
import csv
import sys
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
F1, F2 = 'Figure 1', 'Figure 2'
# (sheet, panel, column letter, column name as printed in the sheet, first row, last row, role)
COLUMNS = [
    # Fig. 1f: 'CESA3 Pearson' coefficent', one column per time point (row 3 holds the time point)
    (F1, '1f', 'Q', '0h', 4, 17, 'generated'),
    (F1, '1f', 'R', '24h', 4, 53, 'generated'),
    (F1, '1f', 'S', '48h', 4, 25, 'generated'),
    (F1, '1f', 'T', '72h', 4, 14, 'generated'),
    (F1, '1f', 'U', '96h', 4, 15, 'generated'),
    # context: Fig. 1e, 'CESA3 density', same time points
    (F1, '1e', 'J', '0h', 4, 17, 'context'),
    (F1, '1e', 'K', '24h', 4, 53, 'context'),
    (F1, '1e', 'L', '48h', 4, 25, 'context'),
    (F1, '1e', 'M', '72h', 4, 14, 'context'),
    (F1, '1e', 'N', '96h', 4, 15, 'context'),
    # context: Fig. 1i, CESA3 curvature correlation of the WT cells at 48 hpd (rows 65-86 of the list)
    (F1, '1i', 'AF', 'CESA3 (WT, 48 hpd)', 65, 86, 'context'),
    # Fig. 2g: Pearson's correlation coeff., WT and pom2-8
    (F2, '2g', 'K', 'WT', 4, 25, 'not-generated'),
    (F2, '2g', 'L', 'pom2-8', 4, 29, 'generated'),
    # context: Fig. 2i, CESA3-curvature correlation of the WT cells
    (F2, '2i', 'S', 'WT', 4, 25, 'context'),
]
# summary cells typed into the sheets: (sheet, panel, column, name, [(label, cell)])
STATS = []
for col, name in zip('QRSTU', ['0h', '24h', '48h', '72h', '96h']):
    STATS.append((F1, '1f', col, name, [('low 95% CI', f'{col}59'), ('high 95% CI', f'{col}60'), ('p', f'{col}62')]))
for col, name in (('K', 'WT'), ('L', 'pom2-8')):
    STATS.append((F2, '2g', col, name, [('Mean', f'{col}33'), ('SD', f'{col}34'), ('low 95% CI', f'{col}35'),
                                        ('high 95% CI', f'{col}36'), ('N (foci)', f'{col}37'), ('p', f'{col}38')]))


def txt(v):
    return v.strip() if isinstance(v, str) else repr(v)


def main(p9, p10):
    ws = {F1: openpyxl.load_workbook(p9)[F1], F2: openpyxl.load_workbook(p10)[F2]}
    with open(HERE / 'PMC9477734-pearson-coefficients.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['sheet', 'panel', 'column', 'cell', 'published', 'role'])
        for sheet, panel, col, name, r0, r1, role in COLUMNS:
            for r in range(r0, r1 + 1):
                v = ws[sheet][f'{col}{r}'].value
                w.writerow([sheet, panel, name, f'{col}{r}', txt(v), role])
    with open(HERE / 'PMC9477734-stated-statistics.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['sheet', 'panel', 'column', 'statistic', 'cell', 'published'])
        for sheet, panel, col, name, items in STATS:
            for label, cell in items:
                w.writerow([sheet, panel, name, label, cell, txt(ws[sheet][cell].value)])


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
