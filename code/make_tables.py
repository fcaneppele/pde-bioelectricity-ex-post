"""make_tables.py -- LaTeX booktabs tables for the manuscript, written to drafts/tables/.
Reads only script outputs (code/output/*.csv) and data/*.csv, so every number in the
tables comes from reproduce_metrics.py / build_stage2_data.py. Run after reproduce_metrics.py."""
import csv
import math
from pathlib import Path

WS = Path(__file__).resolve().parents[1]
OUT, DATA = WS / "code" / "output", WS / "data"
# tables go next to the manuscript in the working folder, and to output/tables in the public repository
TAB = WS / "drafts" / "tables" if (WS / "drafts").exists() else WS / "output" / "tables"
TAB.mkdir(parents=True, exist_ok=True)


def rd(p):
    return list(csv.DictReader(open(p, encoding="utf-8")))


def f1(x):
    return f"{float(x):.1f}".replace("-", "$-$")


def f2(x):
    return f"{float(x):.2f}".replace("-", "$-$")


# ---------- Table 1: editions inventory ----------
vint = rd(DATA / "pde_vintages.csv")
eds = {}
for r in vint:
    e = eds.setdefault(r["edition"], {"role": r["role"], "pub": r["publication_year"], "years": [], "type": r["type"],
                                      "fig": r["figure"], "page": r["printed_page"]})
    e["years"].append(int(r["target_year"]))
ROLE = {"evaluated": "Evaluated", "current": "Current", "in_consultation": "Draft",
        "sensitivity_2035": "Sensitivity"}
lines = []
for name, e in eds.items():
    if e["role"] == "sensitivity_2035" and not name.endswith("medium"):
        continue
    label = name.replace(" NT009 medium", " NT 009/2025$^{a}$")
    fig = e["fig"].split(" (")[0].replace(" (workbook)", "")  # PDE 2026 chart is "Gráfico 83" in the PDF
    fig = fig.replace("Grafico", "Gr\\'afico").replace("Gráfico", "Gr\\'afico")
    ext = {"chart_vector": "vector", "official_workbook": "workbook$^{b}$"}.get(e["type"], "raster")
    lines.append(f"{label} & {e['pub']} & {min(e['years'])}--{max(e['years'])} & {fig}, p.~{e['page']} & {ext} & {ROLE[e['role']]} \\\\")
t1 = r"""\begin{table}[t]
\centering
\caption{PDE editions used in the evaluation. Each row is the historical-trend curve of grid exports of sugarcane bioelectricity. Pub.: year the final report was released (PDE 2027 and PDE 2029: inferred from the data cut-off, October 2018 and July 2019; PDE 2032: study booklet dated 27 December 2022); chart years are the years plotted. Vector charts were read from the PDF drawing commands ($\pm$0.01 GWmed); raster charts were measured in pixels ($\pm$0.02 GWmed; $\pm$0.05 for PDE 2023). Editions PDE 2019--2022 publish only technical-potential and auction-contract curves and are excluded; there are no editions numbered 2018, 2025, 2028 or 2033.}
\label{tab:editions}
\footnotesize
\setlength{\tabcolsep}{3pt}
\resizebox{\linewidth}{!}{\begin{tabular}{llllll}
\toprule
Edition & Pub. & Chart years & Figure, printed page & Chart & Role \\
\midrule
""" + "\n".join(lines) + r"""
\bottomrule
\end{tabular}}

\smallskip
\parbox{0.92\linewidth}{\footnotesize $^{a}$ EPE technical note prepared for the PDE 2035, with low, medium and high scenarios; used as sensitivity. $^{b}$ Values taken from the EPE data workbook published with the chapter; the chart extraction differs from them by at most 0.0041 GWmed.}
\end{table}
"""
(TAB / "tab_editions.tex").write_text(t1, encoding="utf-8")


# ---------- Table 2: results by edition ----------
be = rd(OUT / "by_edition.csv")
L = {r["edition"]: r for r in rd(OUT / "learning.csv")}
lines = []
for r in be:
    l = L[r["edition"]]
    lines.append(f"{r['edition']} & {r['first']}--{r['last']} & {r['n']} & {r['over']}/{r['n']} & {f1(r['mapd'])} & "
                 f"{f1(r['mape'])} & {f1(r['bias'])} & {f1(r['short'])} & {f1(l['jump'])} & "
                 f"{f1(l['plan_cagr_matched'])} & {f1(l['real_cagr'])} \\\\")
EL = rd(OUT / "errors_long.csv")
dd = [float(x["d"]) for x in EL]
aa = [float(x["a"]) for x in EL]
lines.append("\\midrule")
lines.append(f"All pairs & 2014--2025 & {len(EL)} & {sum(v < 0 for v in dd)}/{len(EL)} & "
             f"{f1(sum(abs(v) for v in dd) / len(dd))} & {f1(sum(abs(v) for v in aa) / len(aa))} & "
             f"{f1(sum(dd) / len(dd))} & -- & -- & -- & -- \\\\")
t2 = (r"""\begin{table}[t]
\centering
\caption{Accuracy and growth by edition. Evaluated pairs have lead time $h \geq 0$ and target year $\leq 2025$. MAPD: mean of $|R-P|/P$; MAPE: mean of $|R-P|/R$; bias: mean of $(R-P)/P$; cumulative: $(\sum R - \sum P)/\sum P$ over the evaluated years. Jump-off: $(P-R)/R$ in the first chart year. Error years: target years of the evaluated pairs. Growth: compound annual growth rate of the plan and of realised supply over the same window, from the first chart year (Table~ef{tab:editions}), which may precede the first error year, to the last chart year or 2025, whichever is earlier.}
\label{tab:by_edition}
\footnotesize
\setlength{\tabcolsep}{2.5pt}
\resizebox{\linewidth}{!}{\begin{tabular}{lrrrrrrrrrr}
\toprule
 & & & & \multicolumn{4}{c}{Error (\%)} & & \multicolumn{2}{c}{Growth (\%/yr)} \\
\cmidrule(lr){5-8}\cmidrule(lr){10-11}
Edition & Error years & $n$ & $R<P$ & MAPD & MAPE & Bias & Cumul. & Jump-off (\%) & Plan & Real. \\
\midrule
""" + "\n".join(lines) + r"""
\bottomrule
\end{tabular}}
\end{table}
""")
(TAB / "tab_by_edition.tex").write_text(t2, encoding="utf-8")

# ---------- Table 3: by lead time, with decomposition and no-change benchmark ----------
bh = rd(OUT / "by_horizon.csv")
dec = {r["h"]: r for r in rd(OUT / "decomposition_by_lead.csv")}
bm = {r["h"]: r for r in rd(OUT / "benchmark_nochange.csv")}
lines = []
for r in bh:
    b = bm.get(r["h"])
    gs = f"{float(dec[r['h']]['growth_share']):.0f}"
    bcol = f"{f1(b['mapd_plan'])} & {f1(b['mapd_nochange'])} & {b['n']}" if b else "-- & -- & 0"
    lines.append(f"{r['h']} & {r['n']} & {f1(r['median'])} & {f1(r['mapd'])} & {f1(r['min'])} & {f1(r['max'])} & {gs} & {bcol} \\\\")
t3 = (r"""\begin{table}[t]
\centering
\caption{Deviation from plan by lead time $h$ (target year minus publication year), all evaluated editions pooled. Growth: share of the mean log error $\ln(R/P)$ due to the difference between projected and realised growth since the edition's first chart year; the remainder is the level error, $\ln(R/P)$ in the first chart year. The share exceeds 100\% when the two components have opposite signs, as at $h=9$, where the two remaining editions started below realised supply. No-change benchmark: the last realised value known at publication used as the forecast for every target year, compared with the plan on the same pairs (editions published from 2015). Pairs at different leads share realised years and are not independent.}
\label{tab:by_lead}
\footnotesize
\setlength{\tabcolsep}{3pt}
\begin{tabular}{rrrrrrrrrr}
\toprule
 & & \multicolumn{4}{c}{Deviation from plan (\%)} & & \multicolumn{3}{c}{MAPD on benchmark pairs (\%)} \\
\cmidrule(lr){3-6}\cmidrule(lr){8-10}
$h$ & $n$ & Median & MAPD & Min & Max & Growth (\%) & Plan & No-change & $n$ \\
\midrule
""" + "\n".join(lines) + r"""
\bottomrule
\end{tabular}
\end{table}
""")
(TAB / "tab_by_lead.tex").write_text(t3, encoding="utf-8")

# ---------- Table 4: PDE 2035 against past errors ----------
B = rd(OUT / "bands_pde2035.csv")
G = {r["year"]: r for r in rd(OUT / "growth_band_pde2035.csv")}
yn = lambda v: "yes" if v == "True" else "no"
lines = []
for r in B:
    flag = "$^{a}$" if r["flag"] == "carried" else ""
    g = G[r["year"]]
    gflag = "$^{a}$" if g["flag"] == "carried" else ""
    lines.append(f"{r['year']} & {r['h']} & {r['n_used']}{flag} & {f2(r['P'])} & {f2(r['p90'])} & {f2(r['p90_nearest_rank'])} & "
                 f"{f2(r['max'])} & {r['neg']}/{r['n_used']} & {g['k']} & {g['n_used']}{gflag} & {f2(g['rebased'])} & "
                 f"{f2(g['p90'])} & {f2(g['max'])} \\\\")
t4 = (r"""\begin{table}[t]
\centering
\caption{PDE 2035 compared with the record of past errors, in GWmed. Total past errors: the plan value scaled by $\exp(\cdot)$ of the 90th percentile (linear interpolation, p90; nearest rank, p90nr) and of the maximum of past log errors $\ln(R/P)$ at the same lead time $h$; ``neg.'' counts past errors at that lead that were negative (outcome below plan). Growth errors only: the PDE 2035 growth path re-based on realised 2025 supply, scaled by $\exp(\cdot)$ of the 90th percentile and maximum of past growth errors at the same number of years $k$ since the first chart year (Section~\ref{sec:m_band}); the re-based path is compared with these bounds. $n$: number of past observations used.}
\label{tab:band}
\footnotesize
\setlength{\tabcolsep}{3pt}
\resizebox{\linewidth}{!}{\begin{tabular}{rrrrrrrrrrrrr}
\toprule
 & & & & \multicolumn{4}{c}{Total past errors} & \multicolumn{5}{c}{Growth errors only} \\
\cmidrule(lr){5-8}\cmidrule(lr){9-13}
Year & $h$ & $n$ & PDE 2035 & p90 & p90nr & Max & Neg. & $k$ & $n$ & Re-based & p90 & Max \\
\midrule
""" + "\n".join(lines) + r"""
\bottomrule
\end{tabular}}

\smallskip
\parbox{0.92\linewidth}{\footnotesize $^{a}$ Fewer than three past observations at this $h$ (total errors) or $k$ (growth errors); the observations of the last $h$ or $k$ with at least three are used: for 2035, two errors are available at $h=9$ and none at $k=10$, and three are used from $h=8$ and from $k=9$.}
\end{table}
""")
(TAB / "tab_band.tex").write_text(t4, encoding="utf-8")
print("tables written to", TAB)
