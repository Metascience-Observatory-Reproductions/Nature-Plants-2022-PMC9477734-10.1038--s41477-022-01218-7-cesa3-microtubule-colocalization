"""Print the 'Published vs generated values' HTML table of the README from compare.csv (run replay.py first)."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
groups = [("Fig. 1f, CESA3 Pearson' coefficent (sheet 'Figure 1')", "Figure 1", ["0h", "24h", "48h", "72h", "96h"]),
          ("Fig. 2g, Pearson's correlation coeff. (sheet 'Figure 2')", "Figure 2", ["pom2-8"])]
cols = {}
for r in rows:
    cols.setdefault((r["sheet"], r["column"]), []).append(r)
print("<table>")
print("<tr><th rowspan=\"3\">row in column</th>" + "".join(f"<th colspan=\"{2 * len(c)}\">{t}</th>" for t, _, c in groups) + "</tr>")
print("<tr>" + "".join(f"<th colspan=\"2\">{c}</th>" for _, s, cs in groups for c in cs) + "</tr>")
print("<tr>" + "<th>published</th><th>generated</th>" * sum(len(c) for _, _, c in groups) + "</tr>")


def line(label, i):
    out = f"<tr><td>{label}</td>"
    for _, s, cs in groups:
        for c in cs:
            L = cols[(s, c)]
            j = i if i >= 0 else len(L) - 1
            if j < len(L):
                r = L[j]
                out += f"<td>{r['published']}</td><td>{float(r['generated']):.4f}</td>"
            else:
                out += "<td></td><td></td>"
    print(out + "</tr>")


for i in range(5):
    line(str(i + 1), i)
print("<tr><td colspan=\"13\">&hellip;</td></tr>")
line("last", -1)
print("</table>")
print()
print("Cells (sheet address) of the first row: " + ", ".join(f"{c} {cols[(s, c)][0]['cell']}" for _, s, cs in groups for c in cs) +
      "; of the last row: " + ", ".join(f"{c} {cols[(s, c)][-1]['cell']}" for _, s, cs in groups for c in cs) + ".")
