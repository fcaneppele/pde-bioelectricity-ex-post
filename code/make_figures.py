"""
make_figures.py (v3) -- figures for the multi-edition ex-post evaluation.

Run after reproduce_metrics.py (reads code/output/*.csv and data/*.csv).
Writes workspace/figures/Figure_N.pdf (vector), .tif (1000 dpi, LZW; line-art
requirement of the Energy Policy guide) and .png (300 dpi, preview).

Design: editions are ordered in time, so they use one blue ramp light->dark
(legible in greyscale); realised supply is black; the current plan (PDE 2035)
is orange. Editions whose chart was an embedded raster image (values measured
in pixels: PDE 2023, 2030, 2031, 2035) are drawn dashed. Realised years whose
value conflicts between sources (2014, 2015) use hollow markers.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
WS = HERE.parent
DATA, OUT, FIG = WS / "data", HERE / "output", WS / "figures"
H = 8.76

RAMP = ["#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd", "#1b64be", "#1757ac", "#0f4a96"]
ORANGE, BLACK, GREY, INK = "#d9730d", "#1a1a1a", "#9a9a9a", "#333333"
RASTER = {"PDE 2023", "PDE 2030", "PDE 2031", "PDE 2035"}
CONFLICT = {2014, 2015}
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "<", ">"]
MM = 1 / 25.4

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 7,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.edgecolor": INK, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": 0.6, "grid.color": "#e3e3e3", "grid.linewidth": 0.5, "pdf.fonttype": 42,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
})


def rd(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def load():
    vint = {}
    for r in rd(DATA / "pde_vintages.csv"):
        vint.setdefault(r["edition"], {"role": r["role"], "pub": int(r["publication_year"]), "P": {}})
        vint[r["edition"]]["P"][int(r["target_year"])] = float(r["value_gwmed"])
    real = {int(r["year"]): int(r["realised_gwh"]) / 1000 / H for r in rd(DATA / "realised_series_2014_2025.csv")}
    return vint, real


def save(fig, name):
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / f"{name}.pdf")
    fig.savefig(FIG / f"{name}.png", dpi=300)
    fig.savefig(FIG / f"{name}.tif", dpi=1000, pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)


def realised_line(ax, real, upto=2025, label="Realised (UNICA: MME data to 2018, CCEE from 2019)"):
    ys = sorted(y for y in real if y <= upto)
    ax.plot(ys, [real[y] for y in ys], color=BLACK, lw=2.0, zorder=5, label=label)
    for y in ys:
        ax.plot(y, real[y], "o", ms=4, zorder=6, mec=BLACK, mew=1.0,
                mfc="white" if y in CONFLICT else BLACK)


def twh_axis(ax):
    sec = ax.secondary_yaxis("right", functions=(lambda g: g * H, lambda t: t / H))
    sec.set_ylabel("TWh per year")
    sec.spines["right"].set_visible(True)
    sec.spines["right"].set_linewidth(0.6)


def fig1(vint, real):
    fig, ax = plt.subplots(figsize=(190 * MM, 105 * MM))
    evaluated = [e for e, v in vint.items() if v["role"] == "evaluated"]
    for i, e in enumerate(evaluated):
        P = vint[e]["P"]; ys = sorted(P)
        ax.plot(ys, [P[y] for y in ys], color=RAMP[i], lw=1.4, ls="--" if e in RASTER else "-",
                label=e, zorder=3)
        # no end labels: nine nearly overlapping curves are identified by the legend and the ramp
    P = vint["PDE 2035"]["P"]; ys = sorted(P)
    ax.plot(ys, [P[y] for y in ys], color=ORANGE, lw=1.8, ls="--", label="PDE 2035 (current plan)", zorder=4)
    ax.annotate("2035", (ys[-1], P[ys[-1]]), xytext=(3, 0), textcoords="offset points", fontsize=6.5,
                color=INK, va="center")
    realised_line(ax, real)
    ax.set_xlim(2013.5, 2036.8)
    ax.set_ylim(0, 5)
    ax.set_xticks(range(2014, 2037, 2))
    ax.set_ylabel("Bioelectricity supplied to the grid (GWmed)")
    ax.grid(axis="y")
    twh_axis(ax)
    h, l = ax.get_legend_handles_labels()
    ax.legend(h, l, ncol=3, frameon=False, loc="lower right", handlelength=2.6)
    save(fig, "Figure_1")


def fig2():
    pr = rd(OUT / "errors_long.csv")
    bh = rd(OUT / "by_horizon.csv")
    fig, ax = plt.subplots(figsize=(140 * MM, 80 * MM))
    rng = np.random.default_rng(1)
    eds = sorted({r["edition"] for r in pr})
    for i, e in enumerate(eds):
        q = [r for r in pr if r["edition"] == e]
        x = np.array([int(r["h"]) for r in q]) + rng.uniform(-0.28, 0.28, len(q))
        ax.plot(x, [float(r["d"]) for r in q], MARKERS[i], ms=4.2, mfc=RAMP[i], mec=INK, mew=0.4,
                ls="none", label=e, zorder=3)
    hs = [int(r["h"]) for r in bh]
    ax.plot(hs, [float(r["median"]) for r in bh], color=BLACK, lw=2, zorder=4, label="Median by lead time")
    import matplotlib.transforms as mtrans
    tr = mtrans.blended_transform_factory(ax.transData, ax.transAxes)
    for r in bh:
        ax.text(int(r["h"]), 1.02, f"n={r['n']}", transform=tr, ha="center", va="bottom", fontsize=6, color=GREY)
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xticks(hs)
    ax.set_xlabel("Lead time, years (target year minus publication year)")
    ax.set_ylabel("Deviation from plan, (R − P)/P (%)")
    ax.set_ylim(-50, 17)
    ax.grid(axis="y")
    ax.legend(ncol=1, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=6.5)
    save(fig, "Figure_2")


def fig3():
    L = rd(OUT / "learning.csv")
    keep = [r for r in L if r["role"] in ("evaluated", "current", "in_consultation")]
    fig, ax = plt.subplots(figsize=(140 * MM, 75 * MM))
    x = np.arange(len(keep))
    for i, r in enumerate(keep):
        col = ORANGE if r["role"] == "current" else (GREY if r["role"] == "in_consultation" else RAMP[min(i, 8)])
        rc = r["real_cagr"]
        if rc not in ("", "nan") and r["role"] == "evaluated":
            pm = float(r["plan_cagr_matched"])      # plan growth over exactly the realised window
            ax.plot(i, pm, "o", ms=7, mfc=col, mec=INK, mew=0.6, zorder=4)
            ax.plot(i, float(rc), "D", ms=5, mfc="white", mec=BLACK, mew=1.0, zorder=4)
            ax.plot([i, i], [float(rc), pm], color=GREY, lw=0.8, zorder=2)
            ax.annotate(f"{r['y0'][2:]}-{str(int(float(r['window_end'])))[2:]}", (i, max(pm, float(rc))),
                        xytext=(0, 7), textcoords="offset points", ha="center", fontsize=5.5, color=GREY)
        else:                                       # current plan / draft: full horizon, no outcome yet
            ax.plot(i, float(r["plan_cagr"]), "o", ms=7, mfc=col, mec=INK, mew=0.6, zorder=4)
            ax.annotate(f"{r['y0'][2:]}-{r['yN'][2:]}", (i, float(r["plan_cagr"])), xytext=(0, 7),
                        textcoords="offset points", ha="center", fontsize=5.5, color=GREY)
    ax.axhline(0.61, color=BLACK, lw=1, ls=":", zorder=1)
    ax.annotate("Realised 2014–25: 0.6%/yr", (len(keep) - 0.55, 0.45), ha="right", va="top", fontsize=6, color=INK)
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels([r["edition"].replace("PDE ", "") + ("\ncurrent" if r["role"] == "current" else
                        "\ndraft" if r["role"] == "in_consultation" else "") for r in keep], fontsize=6.5)
    ax.set_xlabel("PDE edition")
    ax.set_ylabel("Compound annual growth rate (%/yr)")
    ax.grid(axis="y")
    from matplotlib.lines import Line2D
    ax.legend([Line2D([], [], marker="o", ls="none", mfc=RAMP[5], mec=INK, ms=7),
               Line2D([], [], marker="D", ls="none", mfc="white", mec=BLACK, ms=5)],
              ["Implied by the plan over the window shown (current/draft: full horizon)",
               "Realised over the same window"],
              frameon=False, loc="lower left", fontsize=6.5)
    save(fig, "Figure_3")


def _band_panel(ax, B, title, med_label, vint, real, base_line=None,
                rng_label="Range of past errors (min–max)", pct_label="10th–90th percentile of past errors"):
    yb = [int(r["year"]) for r in B]
    f = lambda k: [float(r[k]) for r in B]
    ax.fill_between(yb, f("min"), f("max"), color="#cce3fd", lw=0, label=rng_label)
    ax.fill_between(yb, f("p10"), f("p90"), color="#84b9f3", lw=0, label=pct_label)
    ax.plot(yb, f("median"), color="#1757ac", lw=1.4, label=med_label)
    carried = [int(r["year"]) for r in B if r["flag"] == "carried"]
    for y in carried:   # band borrowed from a shorter lead: hatched
        ax.fill_between([y - 0.5, y + 0.5], [0, 0], [4.5, 4.5], facecolor="none", edgecolor=GREY, hatch="///",
                        lw=0, zorder=1)
    P = vint["PDE 2035"]["P"]; ys = sorted(P)
    ax.plot(ys, [P[y] for y in ys], color=ORANGE, lw=1.8, ls="--", label="PDE 2035 (approved report)")
    if base_line is not None:
        ax.plot(yb, f("rebased"), color=ORANGE, lw=1.0, ls=":", label="PDE 2035 growth applied to realised 2025")
    else:
        N = vint["PDE 2035 NT009 medium"]["P"]; yn = sorted(N)
        ax.plot(yn, [N[y] for y in yn], color=GREY, lw=1.2, ls=":", label="EPE NT 009/2025, medium scenario")
    realised_line(ax, real, label="Realised (MME data to 2018, CCEE from 2019)")
    ax.set_xlim(2013.5, 2035.8)
    ax.set_ylim(0, 4.5)
    ax.set_xticks(range(2015, 2036, 2))
    ax.set_ylabel("GWmed")
    ax.set_title(title, loc="left", fontsize=8)
    ax.grid(axis="y")
    twh_axis(ax)
    ax.legend(frameon=False, loc="lower left", fontsize=6, ncol=2)


def fig4(vint, real):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(140 * MM, 150 * MM), sharex=True)
    _band_panel(a1, rd(OUT / "bands_pde2035.csv"), "(a) Total past errors (level and growth), by lead time",
                "Plan adjusted by median past error", vint, real)
    _band_panel(a2, rd(OUT / "growth_band_pde2035.csv"), "(b) Past growth errors only, from realised 2025",
                "Re-based plan adjusted by median past growth error", vint, real, base_line=True,
                rng_label="Range of past growth errors (min–max)",
                pct_label="10th–90th percentile of past growth errors")
    fig.tight_layout()
    save(fig, "Figure_4")


if __name__ == "__main__":
    vint, real = load()
    fig1(vint, real); fig2(); fig3(); fig4(vint, real)
    print("figures written to", FIG)
