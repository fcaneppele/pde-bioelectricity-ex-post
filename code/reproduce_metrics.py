"""
reproduce_metrics.py  (v3, November 2026) -- multi-edition ex-post evaluation

Ex-post evaluation of the EPE Plano Decenal de Expansao de Energia (PDE)
'historical-trend' projections of sugarcane bioelectricity supplied to the
Brazilian grid (SIN), editions PDE 2023-2034, against realised supply 2014-2025,
plus an illustrative empirical uncertainty band for the current plan (PDE 2035).

USAGE
    python reproduce_metrics.py            full multi-edition analysis
    python reproduce_metrics.py --legacy   v2 analysis (PDE 2027 only, legacy
                                           anchors + linear interpolation); its
                                           output must equal inputs/Zenodo/metrics_output.txt

INPUTS (workspace/data/)
    pde_vintages.csv               projections, long format (Etapa 2)
    realised_series_2014_2025.csv  realised supply, GWh (Etapa 2)

DEFINITIONS
    P  projected value, R realised value (TWh; GWmed x 8.76)
    deviation from plan     d  = (R - P) / P * 100
    APE term (conventional) a  = (R - P) / R * 100 ; MAPE = mean |a|
    log error               e  = ln(R / P)          (used for empirical bands)
    lead time               h  = target year - publication year of the edition
    evaluated pairs: editions with role 'evaluated', 0 <= h, target year <= 2025.

STATISTICAL CAVEATS (carried from v2)
    Small n, errors are serially and cross-sectionally dependent (overlapping
    editions share realised years and methodology). All regressions are
    EXPLORATORY and descriptive; no causal inference. Empirical bands follow
    the spirit of Kaack et al. (2017): quantiles of past errors by lead time.
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
WS = HERE.parent
DATA = WS / "data"
OUT = HERE / "output"
H = 8.76                 # TWh per GWmed (8,760 h)
HOURS_PER_YEAR = 8760    # legacy constant
LAST_REALISED = 2025

# --------------------------------------------------------------------------
# LEGACY (v2) -- PDE 2027 only. Kept verbatim in logic and formatting so that
# `--legacy` reproduces inputs/Zenodo/metrics_output.txt exactly.
# --------------------------------------------------------------------------
L_YEARS = np.arange(2017, 2026)
L_EVAL = L_YEARS >= 2018
L_REALISED_TWH = np.array([21305, 21583, 22407, 22604, 20202, 18397, 20973, 21218, 20409]) / 1000.0
L_ANCHOR_YEARS = [2017, 2022, 2027]
L_ANCHOR_TWH = [21.3, 28.2, 36.3]
L_PROJECTED_TWH = np.round(np.interp(L_YEARS, L_ANCHOR_YEARS, L_ANCHOR_TWH), 1)
L_PDE2035_2035_GWMED = {"low": 3.8, "reference": 4.0, "high": 4.2}


def legacy_report(out=sys.stdout):
    p = lambda *a, **k: print(*a, **k, file=out)
    YEARS, EVAL, REALISED_TWH, PROJECTED_TWH = L_YEARS, L_EVAL, L_REALISED_TWH, L_PROJECTED_TWH
    ANCHOR_TWH = L_ANCHOR_TWH
    dev_p = (REALISED_TWH - PROJECTED_TWH) / PROJECTED_TWH * 100
    ape_r = (REALISED_TWH - PROJECTED_TWH) / REALISED_TWH * 100

    p(f"{'Year':<12}{'Realised':>10}{'Projected':>11}{'Dev.plan%':>11}{'APE(R)%':>10}")
    for y, r, pp, dp, dr, ev in zip(YEARS, REALISED_TWH, PROJECTED_TWH, dev_p, ape_r, EVAL):
        label = f"{y}" + ("" if ev else " (base)")
        p(f"{label:<12}{r:>10.3f}{pp:>11.1f}{dp:>11.2f}{dr:>10.2f}")

    d, a = dev_p[EVAL], ape_r[EVAL]
    R, P, Y = REALISED_TWH[EVAL], PROJECTED_TWH[EVAL], YEARS[EVAL]
    p("\nEVALUATION WINDOW 2018-2025 (n = 8)")
    p(f"  Mean absolute deviation from plan (MAPD): {np.mean(np.abs(d)):.2f} %")
    p(f"  Mean signed deviation from plan (bias):   {np.mean(d):.2f} %")
    p(f"  Conventional MAPE (denominator = R):      {np.mean(np.abs(a)):.2f} %")
    p(f"  Years with R < P:                          {int(np.sum(d < 0))} of {d.size}")
    p(f"  Cumulative projected / realised (TWh):     {P.sum():.1f} / {R.sum():.1f}")
    p(f"  Cumulative shortfall (TWh):                {P.sum() - R.sum():.1f} "
      f"({(R.sum() - P.sum()) / P.sum() * 100:.1f} % of cumulative plan)")

    t = stats.linregress(Y, d)
    p("\n  EXPLORATORY OLS, deviation from plan vs. year:")
    p(f"    slope = {t.slope:.2f} pp/yr (SE {t.stderr:.2f}), R^2 = {t.rvalue**2:.2f}, p = {t.pvalue:.4f}")
    u = stats.linregress(Y, R)
    tcrit = stats.t.ppf(0.975, Y.size - 2)
    p("  EXPLORATORY OLS, realised supply vs. year:")
    p(f"    slope = {u.slope:.2f} TWh/yr, 95% CI [{u.slope - tcrit*u.stderr:.2f}, "
      f"{u.slope + tcrit*u.stderr:.2f}], R^2 = {u.rvalue**2:.2f}, p = {u.pvalue:.2f}")
    p(f"  Plan slope: {(ANCHOR_TWH[1]-ANCHOR_TWH[0])/5:.2f} TWh/yr (2017-22), "
      f"{(ANCHOR_TWH[2]-ANCHOR_TWH[1])/5:.2f} TWh/yr (2022-27)")

    p("\nGROWTH RATES")
    p(f"  Plan CAGR 2017-2027:      {((ANCHOR_TWH[2]/ANCHOR_TWH[0])**(1/10)-1)*100:.1f} %/yr")
    p(f"  Realised CAGR 2017-2025:  {((REALISED_TWH[-1]/REALISED_TWH[0])**(1/8)-1)*100:.1f} %/yr")
    g2025 = REALISED_TWH[-1] * 1000 / HOURS_PER_YEAR
    p(f"  Realised 2025 = {g2025:.2f} GWmed")
    for k, v in L_PDE2035_2035_GWMED.items():
        p(f"  PDE 2035 {k:<9} {v:.1f} GWmed = {v*HOURS_PER_YEAR/1000:.1f} TWh; "
          f"required CAGR 2025-2035 = {((v/g2025)**(1/10)-1)*100:.1f} %/yr")
    p(f"  PDE 2027 value for 2027: 36.3 TWh = {36.3*1000/HOURS_PER_YEAR:.2f} GWmed")


# --------------------------------------------------------------------------
# DATA
# --------------------------------------------------------------------------
def load_vintages():
    rows = list(csv.DictReader(open(DATA / "pde_vintages.csv", encoding="utf-8")))
    ed = {}
    for r in rows:
        e = ed.setdefault(r["edition"], {"role": r["role"], "pub": int(r["publication_year"]), "P": {}})
        e["P"][int(r["target_year"])] = float(r["value_gwmed"]) * H
    return ed


def load_realised(variant="base"):
    rows = list(csv.DictReader(open(DATA / "realised_series_2014_2025.csv", encoding="utf-8")))
    R = {int(r["year"]): int(r["realised_gwh"]) / 1000.0 for r in rows}
    if variant == "ccee_2016_2018":      # decision 2: CCEE-based UNICA values
        R.update({2016: 21.236, 2017: 21.444, 2018: 21.581})
    elif variant == "epe_2014_2015":     # decision 3: EPE Conjuntura (rounded GWmed x 8.76)
        R.update({2014: 2.1 * H, 2015: 2.5 * H})
    return R


def pairs(ed, R):
    """Evaluated forecast-realisation pairs."""
    out = []
    for name, e in ed.items():
        if e["role"] != "evaluated":
            continue
        for y, P in sorted(e["P"].items()):
            h = y - e["pub"]
            if h < 0 or y > LAST_REALISED or y not in R:
                continue
            r = R[y]
            out.append(dict(edition=name, pub=e["pub"], year=y, h=h, P=P, R=r,
                            d=(r - P) / P * 100, a=(r - P) / r * 100, e=np.log(r / P)))
    return out


def cagr(v0, v1, n):
    return ((v1 / v0) ** (1 / n) - 1) * 100


# --------------------------------------------------------------------------
# ANALYSIS
# --------------------------------------------------------------------------
def analyse(ed, R, p, write_csv=True):
    pr = pairs(ed, R)
    names = [n for n, e in ed.items() if e["role"] == "evaluated"]

    p("=" * 78)
    p("1. MAGNITUDE AND BIAS BY EDITION  (pairs with h >= 0 and target year <= 2025)")
    p("=" * 78)
    p(f"{'Edition':<10}{'pub':>5}{'years':>11}{'n':>4}{'MAPD%':>8}{'bias%':>8}{'MAPE%':>8}"
      f"{'R<P':>6}{'cumP':>8}{'cumR':>8}{'short%':>8}")
    by_ed = []
    for n in names:
        q = [x for x in pr if x["edition"] == n]
        if not q:
            continue
        d = np.array([x["d"] for x in q]); a = np.array([x["a"] for x in q])
        P = sum(x["P"] for x in q); Rr = sum(x["R"] for x in q)
        row = dict(edition=n, pub=q[0]["pub"], first=q[0]["year"], last=q[-1]["year"], n=len(q),
                   mapd=np.mean(np.abs(d)), bias=np.mean(d), mape=np.mean(np.abs(a)),
                   over=int(np.sum(d < 0)), cumP=P, cumR=Rr, short=(Rr - P) / P * 100)
        by_ed.append(row)
        p(f"{n:<10}{row['pub']:>5}{row['first']:>6}-{row['last']:<4}{row['n']:>4}{row['mapd']:>8.1f}"
          f"{row['bias']:>8.1f}{row['mape']:>8.1f}{row['over']:>3}/{row['n']:<2}{P:>8.1f}{Rr:>8.1f}{row['short']:>8.1f}")
    d_all = np.array([x["d"] for x in pr])
    p(f"\nALL PAIRS: n = {len(pr)} from {len(by_ed)} editions; R < P in {int(np.sum(d_all < 0))} of {len(pr)}")
    p(f"  pooled MAPD = {np.mean(np.abs(d_all)):.1f} %, pooled bias = {np.mean(d_all):.1f} %, "
      f"median deviation = {np.median(d_all):.1f} %")
    p("  (pairs share realised years across editions: NOT independent observations)")

    # ---------------------------------------------------------------- horizon
    p("\n" + "=" * 78)
    p("2. ERROR BY LEAD TIME h = target year - publication year")
    p("=" * 78)
    p(f"{'h':>3}{'n':>4}{'editions':>9}{'bias%':>8}{'median%':>9}{'MAPD%':>8}{'min%':>8}{'max%':>8}")
    by_h = []
    for h in sorted({x["h"] for x in pr}):
        q = [x for x in pr if x["h"] == h]
        d = np.array([x["d"] for x in q])
        row = dict(h=h, n=len(q), bias=d.mean(), median=np.median(d), mapd=np.abs(d).mean(),
                   min=d.min(), max=d.max(), e=np.array([x["e"] for x in q]))
        by_h.append(row)
        p(f"{h:>3}{len(q):>4}{len(q):>9}{row['bias']:>8.1f}{row['median']:>9.1f}{row['mapd']:>8.1f}"
          f"{row['min']:>8.1f}{row['max']:>8.1f}")
    hh = np.array([x["h"] for x in pr]); dd = np.array([x["d"] for x in pr])
    t = stats.linregress(hh, np.abs(dd))
    p(f"\n  DESCRIPTIVE OLS |deviation| vs h (all {len(pr)} pairs): slope = {t.slope:.2f} pp per year of lead, "
      f"R^2 = {t.rvalue**2:.2f}  (no standard error reported: pairs are not independent)")
    t2 = stats.linregress(hh, dd)
    p(f"  DESCRIPTIVE OLS signed deviation vs h:            slope = {t2.slope:.2f} pp per year of lead, "
      f"R^2 = {t2.rvalue**2:.2f}")
    loo_e = [stats.linregress([x["h"] for x in pr if x["edition"] != n], [abs(x["d"]) for x in pr if x["edition"] != n]).slope
             for n in names]
    yrs = sorted({x["year"] for x in pr})
    loo_y = [stats.linregress([x["h"] for x in pr if x["year"] != y], [abs(x["d"]) for x in pr if x["year"] != y]).slope
             for y in yrs]
    p(f"  Leave-one-edition-out slope range:     {min(loo_e):.2f} to {max(loo_e):.2f} pp/yr ({len(names)} fits)")
    p(f"  Leave-one-target-year-out slope range: {min(loo_y):.2f} to {max(loo_y):.2f} pp/yr ({len(yrs)} fits)")
    rho = stats.spearmanr([x["h"] for x in by_h], [x["mapd"] for x in by_h])
    p(f"  Spearman rho (h, MAPD by h) = {rho.correlation:.2f} over {len(by_h)} lead times")
    p("  Within-edition check (does |d| grow with h inside each edition?):")
    for n in names:
        q = [x for x in pr if x["edition"] == n]
        if len(q) >= 4:
            s = stats.linregress([x["h"] for x in q], [abs(x["d"]) for x in q])
            p(f"    {n:<10} n={len(q):>2}  slope = {s.slope:6.2f} pp/yr of lead")

    # ------------------------------------------------- no-change (persistence) benchmark
    p("\n  NO-CHANGE BENCHMARK: forecast every target year with the last realised value known at")
    p("  publication, R(pub - 1). Same pairs; editions whose R(pub - 1) is in the series (pub >= 2015).")
    bm = [x for x in pr if (x["pub"] - 1) in R]
    dn = np.array([(x["R"] - R[x["pub"] - 1]) / R[x["pub"] - 1] * 100 for x in bm])
    dp = np.array([x["d"] for x in bm])
    p(f"    pairs = {len(bm)} from {len({x['edition'] for x in bm})} editions")
    p(f"    plan:      MAPD = {np.mean(np.abs(dp)):.1f} %, bias = {np.mean(dp):.1f} %")
    p(f"    no-change: MAPD = {np.mean(np.abs(dn)):.1f} %, bias = {np.mean(dn):.1f} %")
    p(f"    no-change closer to outcome in {int(np.sum(np.abs(dn) < np.abs(dp)))} of {len(bm)} pairs")
    bench = []
    for h in sorted({x["h"] for x in bm}):
        ii = [i for i, x in enumerate(bm) if x["h"] == h]
        bench.append(dict(h=h, n=len(ii), mapd_plan=np.mean(np.abs(dp[ii])), mapd_nochange=np.mean(np.abs(dn[ii]))))
        p(f"    h={h}: n={len(ii):>2}  MAPD plan {bench[-1]['mapd_plan']:5.1f} %  no-change {bench[-1]['mapd_nochange']:5.1f} %")

    # --------------------------------------------------- level vs growth / learning
    p("\n" + "=" * 78)
    p("3. LEARNING ACROSS EDITIONS: LEVEL (jump-off) AND GROWTH RATE")
    p("=" * 78)
    p("  jump-off = first chart year of each edition (base/estimated year), compared with realised")
    p(f"{'Edition':<22}{'pub':>5}{'y0':>6}{'P(y0)':>8}{'R(y0)':>8}{'jump%':>8}{'yN':>6}{'P(yN)':>8}"
      f"{'planCAGR%':>10}{'realCAGR%':>10}")
    learn = []
    for n, e in ed.items():
        ys = sorted(e["P"]); y0, yN = ys[0], ys[-1]
        P0, PN = e["P"][y0], e["P"][yN]
        jump = (P0 - R[y0]) / R[y0] * 100 if y0 in R else np.nan
        g = cagr(P0, PN, yN - y0)
        yr = min(yN, LAST_REALISED)
        gr = cagr(R[y0], R[yr], yr - y0) if (y0 in R and yr > y0) else np.nan
        gm = cagr(P0, e["P"][yr], yr - y0) if (y0 in R and yr > y0) else np.nan   # plan, same window
        learn.append(dict(edition=n, role=e["role"], pub=e["pub"], y0=y0, P0=P0, R0=R.get(y0, np.nan),
                          jump=jump, yN=yN, PN=PN, plan_cagr=g, real_cagr=gr, plan_cagr_matched=gm,
                          window_end=yr if (y0 in R and yr > y0) else np.nan))
        p(f"{n:<22}{e['pub']:>5}{y0:>6}{P0/H:>8.2f}{(R[y0]/H if y0 in R else float('nan')):>8.2f}"
          f"{jump:>8.1f}{yN:>6}{PN/H:>8.2f}{g:>10.2f}{gr:>10.2f}")
    ev = [x for x in learn if x["role"] == "evaluated"]
    s = stats.linregress([x["pub"] for x in ev], [x["plan_cagr"] for x in ev])
    p(f"\n  EXPLORATORY OLS plan CAGR vs publication year (evaluated editions, n={len(ev)}): "
      f"slope = {s.slope:.3f} pp per year, R^2 = {s.rvalue**2:.2f}")
    p(f"  Mean plan CAGR, evaluated editions: {np.mean([x['plan_cagr'] for x in ev]):.2f} %/yr; "
      f"range {min(x['plan_cagr'] for x in ev):.2f} to {max(x['plan_cagr'] for x in ev):.2f}")
    p(f"  Realised CAGR 2014-2025: {cagr(R[2014], R[2025], 11):.2f} %/yr; 2017-2025: {cagr(R[2017], R[2025], 8):.2f} %/yr")
    p("\n  Level revision for a fixed target year (GWmed):")
    for ty in (2020, 2023, 2025):
        vals = [(n, e["P"][ty] / H) for n, e in ed.items() if ty in e["P"] and e["role"] in ("evaluated", "current")]
        p(f"    target {ty}: " + "; ".join(f"{n.replace('PDE ', '')}={v:.2f}" for n, v in vals)
          + f"; realised = {R[ty]/H:.2f}")

    p("\n  Growth over the SAME window (first chart year to min(last chart year, 2025)), %/yr:")
    for x in ev:
        if not np.isnan(x["plan_cagr_matched"]):
            p(f"    {x['edition']:<10} {x['y0']}-{int(x['window_end'])}: plan {x['plan_cagr_matched']:5.2f}  "
              f"realised {x['real_cagr']:5.2f}  gap {x['plan_cagr_matched'] - x['real_cagr']:5.2f} pp")
    mm = [x for x in ev if not np.isnan(x["plan_cagr_matched"])]
    p(f"    mean over {len(mm)} editions: plan {np.mean([x['plan_cagr_matched'] for x in mm]):.2f}, "
      f"realised {np.mean([x['real_cagr'] for x in mm]):.2f} %/yr; plan > realised in "
      f"{sum(x['plan_cagr_matched'] > x['real_cagr'] for x in mm)} of {len(mm)}")

    # decomposition of each log error into level (jump-off) and growth components
    p("\n  DECOMPOSITION of each log error e = ln(R_t/P_t) = level + growth, where")
    p("    level  = ln(R_y0/P_y0)  (jump-off error, y0 = first chart year)")
    p("    growth = ln(R_t/R_y0) - ln(P_t/P_y0)  (realised minus projected growth since y0)")
    first = {x["edition"]: x for x in learn}
    for x in pr:
        f0 = first[x["edition"]]
        x["level"] = float(np.log(f0["R0"] / f0["P0"]))
        x["growth"] = float(x["e"] - x["level"])
    dec = []
    p(f"{'h':>5}{'n':>4}{'mean e':>9}{'level':>9}{'growth':>9}{'growth share':>14}")
    for h in sorted({x["h"] for x in pr}):
        q = [x for x in pr if x["h"] == h]
        me, ml, mg = (np.mean([x[k] for x in q]) for k in ("e", "level", "growth"))
        dec.append(dict(h=h, n=len(q), mean_e=me, mean_level=ml, mean_growth=mg, growth_share=mg / me * 100))
        p(f"{h:>5}{len(q):>4}{me:>9.3f}{ml:>9.3f}{mg:>9.3f}{mg / me * 100:>13.0f}%")
    for lo, hi in ((0, 2), (3, 5), (6, 9)):
        q = [x for x in pr if lo <= x["h"] <= hi]
        me, ml, mg = (np.mean([x[k] for x in q]) for k in ("e", "level", "growth"))
        p(f"    h {lo}-{hi}: n={len(q):>2}  mean e {me:.3f} = level {ml:.3f} + growth {mg:.3f} "
          f"(growth share {mg / me * 100:.0f}%)")

    p("\n  Deviation at a COMMON lead, by edition (does the error shrink in later editions?), %:")
    for h in (0, 1, 2, 3):
        q = sorted([x for x in pr if x["h"] == h], key=lambda x: (x["pub"], x["edition"]))
        p(f"    h={h}: " + "; ".join(f"{x['edition'].replace('PDE ', '')} {x['d']:.1f}" for x in q))
        if len(q) >= 4:
            s = stats.linregress([x["pub"] for x in q], [x["d"] for x in q])
            p(f"          descriptive slope of deviation on publication year: {s.slope:+.2f} pp per year")

    # ----------------------------------------------------------- empirical bands
    p("\n" + "=" * 78)
    p("4. EMPIRICAL UNCERTAINTY BAND FOR PDE 2035 (illustrative, Kaack et al. 2017 spirit)")
    p("=" * 78)
    p("  (a) TOTAL-ERROR BAND: band(h) = P2035(h) x exp(quantile of past log errors ln(R/P) at the same lead h)")
    p("  quantiles: 10th-90th percentile, linear interpolation (p10/p90) and nearest-rank (p90nr); min-max;")
    p("  requires n(h) >= 3; for h with n < 3 the errors of the LAST lead with n >= 3 are used (flag 'carried').")
    p("  NOTE: the comparison 'plan above band' is equivalent to 'past errors at this lead were negative in more")
    p("  than the stated share of cases'; it does not test the level of PDE 2035 itself (see (b)).")
    eh = {x["h"]: x["e"] for x in by_h}
    usable = [h for h in sorted(eh) if eh[h].size >= 3]
    e35 = ed["PDE 2035"]
    bands = []
    last, last_h = None, None
    p(f"{'year':>6}{'h':>3}{'n':>4}{'used':>6}{'P2035':>8}{'p10':>7}{'med':>7}{'p90':>7}{'p90nr':>7}"
      f"{'min':>7}{'max':>7}{'neg/n':>7}  (GWmed)")
    for y in sorted(e35["P"]):
        h = y - e35["pub"]
        if h < 0:
            continue
        if h in usable:
            e = eh[h]; flag = ""; last, last_h = e, h
        else:
            e, flag = last, "carried"
        q10, q50, q90 = np.percentile(e, [10, 50, 90])
        q90nr = np.percentile(e, 90, method="inverted_cdf")
        P = e35["P"][y] / H
        row = dict(year=y, h=h, n=(eh[h].size if h in eh else 0), n_used=e.size, h_used=(h if not flag else last_h),
                   P=P, p10=P*np.exp(q10), median=P*np.exp(q50), p90=P*np.exp(q90), p90_nearest_rank=P*np.exp(q90nr),
                   min=P*np.exp(e.min()), max=P*np.exp(e.max()), neg=int(np.sum(e < 0)), flag=flag)
        row.update(above_p90=row["P"] > row["p90"], above_p90nr=row["P"] > row["p90_nearest_rank"],
                   above_max=row["P"] > row["max"])
        bands.append(row)
        p(f"{y:>6}{h:>3}{row['n']:>4}{e.size:>4}{('' if not flag else '@' + str(last_h)):>2}{P:>8.2f}{row['p10']:>7.2f}"
          f"{row['median']:>7.2f}{row['p90']:>7.2f}{row['p90_nearest_rank']:>7.2f}{row['min']:>7.2f}{row['max']:>7.2f}"
          f"{row['neg']:>4}/{e.size:<2}  {flag}")
    for k, lab in (("above_p90", "p90 (linear)"), ("above_p90nr", "p90 (nearest rank)"), ("above_max", "maximum")):
        yy = [b["year"] for b in bands if b[k]]
        cont = yy and all(b[k] for b in bands if b["year"] >= yy[0])
        p(f"  PDE 2035 above {lab:<19}: from {yy[0] if yy else 'never'} (h={yy[0] - e35['pub'] if yy else '-'})"
          f"{' onward' if cont else ' (not continuous)'}")

    # (b) growth-only band: removes the jump-off (level) error, which was large in past editions
    p("\n  (b) GROWTH-ONLY BAND: past growth errors g = ln(R_t/R_y0) - ln(P_t/P_y0) by k = t - y0 (years since")
    p("  the edition's first chart year), all evaluated editions, t <= 2025. Applied to PDE 2035 re-based on")
    p("  realised 2025: band(t) = R_2025 x (P_t / P_2025) x exp(quantile of g at k = t - 2025). n(k) >= 3, else")
    p("  the last k with n >= 3 is used.")
    gk = {}
    for n in names:
        e = ed[n]; y0 = min(e["P"])
        for y, P in e["P"].items():
            if y0 < y <= LAST_REALISED and y in R and y0 in R:
                gk.setdefault(y - y0, []).append(np.log(R[y] / R[y0]) - np.log(P / e["P"][y0]))
    gk = {k: np.array(v) for k, v in gk.items()}
    usable_k = [k for k in sorted(gk) if gk[k].size >= 3]
    y035 = min(e35["P"])
    gband, lastg, lastk = [], None, None
    p(f"{'year':>6}{'k':>3}{'n':>4}{'P2035':>8}{'rebased':>8}{'p10':>7}{'med':>7}{'p90':>7}{'min':>7}{'max':>7}{'neg/n':>7}")
    for y in sorted(e35["P"]):
        k = y - y035
        if k <= 0:
            continue
        if k in usable_k:
            g = gk[k]; flag = ""; lastg, lastk = g, k
        else:
            g, flag = lastg, "carried"
        base = R[LAST_REALISED] / H * e35["P"][y] / e35["P"][y035]
        q10, q50, q90 = np.percentile(g, [10, 50, 90])
        P = e35["P"][y] / H
        row = dict(year=y, k=k, n=(gk[k].size if k in gk else 0), n_used=g.size, P=P, rebased=base,
                   p10=base*np.exp(q10), median=base*np.exp(q50), p90=base*np.exp(q90),
                   min=base*np.exp(g.min()), max=base*np.exp(g.max()), neg=int(np.sum(g < 0)), flag=flag)
        row.update(above_p90=base > row["p90"], above_max=base > row["max"])  # compare the RE-BASED path
        gband.append(row)
        p(f"{y:>6}{k:>3}{row['n']:>4}{P:>8.2f}{base:>8.2f}{row['p10']:>7.2f}{row['median']:>7.2f}{row['p90']:>7.2f}"
          f"{row['min']:>7.2f}{row['max']:>7.2f}{row['neg']:>4}/{g.size:<2}  {flag}")
    for kk, lab in (("above_p90", "p90"), ("above_max", "maximum")):
        yy = [b["year"] for b in gband if b[kk]]
        cont = yy and all(b[kk] for b in gband if b["year"] >= yy[0])
        p(f"  re-based PDE 2035 above growth-only {lab:<8}: from {yy[0] if yy else 'never'}{' onward' if cont else ''}")

    # (c) retrospective coverage of the total-error band (leave one edition out)
    p("\n  (c) RETROSPECTIVE COVERAGE CHECK (leave one edition out): for each evaluated pair, a p10-p90 band is")
    p("  built from the OTHER editions' log errors at the same lead (n >= 3) and we count whether the realised")
    p("  value fell inside. Nominal coverage of a p10-p90 band = 80%.")
    inside = below = above = 0
    for x in pr:
        others = np.array([z["e"] for z in pr if z["h"] == x["h"] and z["edition"] != x["edition"]])
        if others.size < 3:
            continue
        lo, hi = np.percentile(others, [10, 90])
        if x["e"] < lo:
            below += 1
        elif x["e"] > hi:
            above += 1
        else:
            inside += 1
    tot = inside + below + above
    p(f"    pairs checked = {tot}; inside = {inside} ({inside / tot * 100:.0f}%); below p10 = {below}; above p90 = {above}")
    g25 = R[2025] / H
    p(f"\n  Realised 2025 = {g25:.2f} GWmed. PDE 2035 value for 2035 = {e35['P'][2035]/H:.2f} GWmed "
      f"-> required CAGR 2025-2035 = {cagr(g25, e35['P'][2035]/H, 10):.2f} %/yr")
    for k in ("PDE 2035 NT009 low", "PDE 2035 NT009 medium", "PDE 2035 NT009 high", "PDE 2036"):
        if k in ed:
            v = ed[k]["P"][2035] / H
            p(f"  {k:<22} 2035 = {v:.2f} GWmed -> required CAGR 2025-2035 = {cagr(g25, v, 10):.2f} %/yr"
              f"; vs approved PDE 2035: {(v / (e35['P'][2035] / H) - 1) * 100:+.1f} %")

    if write_csv:
        OUT.mkdir(exist_ok=True)
        _w(OUT / "errors_long.csv", [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()} for x in pr])
        _w(OUT / "by_edition.csv", [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()} for x in by_ed])
        _w(OUT / "by_horizon.csv", [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items() if k != "e"} for x in by_h])
        _w(OUT / "learning.csv", [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()} for x in learn])
        _w(OUT / "bands_pde2035.csv", [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()} for x in bands])
        _w(OUT / "growth_band_pde2035.csv", [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()} for x in gband])
        _w(OUT / "decomposition_by_lead.csv", [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()} for x in dec])
        _w(OUT / "benchmark_nochange.csv", [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()} for x in bench])
    return dict(pairs=pr, by_ed=by_ed, by_h=by_h, learn=learn, bands=bands)


def _w(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def sensitivity(ed, p):
    p("\n" + "=" * 78)
    p("5. SENSITIVITY OF HEADLINE NUMBERS TO REALISED-SERIES CHOICES")
    p("=" * 78)
    p(f"{'variant':<34}{'n':>4}{'pooled MAPD%':>14}{'pooled bias%':>14}{'R<P':>8}")
    for v, lab in (("base", "base (UNICA long series)"),
                   ("ccee_2016_2018", "CCEE values 2016-2018"),
                   ("epe_2014_2015", "EPE values 2014-2015")):
        pr = pairs(ed, load_realised(v))
        d = np.array([x["d"] for x in pr])
        p(f"{lab:<34}{len(pr):>4}{np.mean(np.abs(d)):>14.2f}{np.mean(d):>14.2f}{int(np.sum(d < 0)):>5}/{len(pr)}")
    # realised growth and band crossing under the realised-series variants
    for v in ("base", "epe_2014_2015"):
        Rv = load_realised(v)
        p(f"  realised CAGR 2014-2025 ({v}): {cagr(Rv[2014], Rv[2025], 11):.2f} %/yr")

    p("\n  DATING SENSITIVITY")
    R = load_realised()
    pr = pairs(ed, R)
    for lab, sel in (("h >= 1 only (drop pairs in the publication year)", [x for x in pr if x["h"] >= 1]),):
        d = np.array([x["d"] for x in sel])
        s = stats.linregress([x["h"] for x in sel], np.abs(d))
        p(f"  {lab}: n = {len(sel)}, R<P {int(np.sum(d < 0))}/{len(sel)}, MAPD {np.mean(np.abs(d)):.1f} %, "
          f"bias {np.mean(d):.1f} %, slope {s.slope:.2f} pp/yr")
    ed1 = {n: dict(e, pub=e["pub"] + 1) for n, e in ed.items()}
    sel = pairs(ed1, R)
    d = np.array([x["d"] for x in sel])
    s = stats.linregress([x["h"] for x in sel], np.abs(d))
    p(f"  all publication years + 1: n = {len(sel)}, R<P {int(np.sum(d < 0))}/{len(sel)}, "
      f"MAPD {np.mean(np.abs(d)):.1f} %, bias {np.mean(d):.1f} %, slope {s.slope:.2f} pp/yr")

    p("\n  EXTRACTION TOLERANCE: pairs whose |P - R| is within the stated chart tolerance (sign unresolved):")
    unc = {}
    for r in csv.DictReader(open(DATA / "pde_vintages.csv", encoding="utf-8")):
        unc[(r["edition"], int(r["target_year"]))] = float(r["uncertainty_gwmed"])
    amb = [x for x in pr if abs(x["P"] - x["R"]) / H <= unc[(x["edition"], x["year"])]]
    for x in amb:
        p(f"    {x['edition']} {x['year']}: P {x['P']/H:.3f} vs R {x['R']/H:.3f} GWmed, tolerance "
          f"+/-{unc[(x['edition'], x['year'])]:.2f}")
    p(f"    {len(amb)} pair(s); R<P count would range from {int(sum(x['d'] < 0 for x in pr)) - sum(x['d'] < 0 for x in amb)}"
      f" to {int(sum(x['d'] < 0 for x in pr)) + sum(x['d'] >= 0 for x in amb)} of {len(pr)}")

    # PDE 2027 with digitized annual values vs legacy interpolation
    R = load_realised()
    q = [x for x in pairs(ed, R) if x["edition"] == "PDE 2027"]
    d = np.array([x["d"] for x in q])
    p(f"\n  PDE 2027, annual values (EPE workbook) (2018-2025, n={len(q)}): MAPD = {np.mean(np.abs(d)):.2f} %, "
      f"bias = {np.mean(d):.2f} %, cumulative shortfall = {sum(x['P'] for x in q) - sum(x['R'] for x in q):.1f} TWh")
    p("  (legacy v2 with linear interpolation between anchors: MAPD 22.84 %, shortfall 53.7 TWh)")


def extras(ed, p):
    """Cycle-2 additions (Etapa 7): dating, benchmark in physical units, absolute accuracy at common
    leads, duration-matched growth for the current plan, band sensitivities, cane vs export intensity."""
    R = load_realised()
    pr = pairs(ed, R)
    p("\n" + "=" * 78)
    p("6. ADDITIONAL CHECKS (Etapa 7, cycle 2)")
    p("=" * 78)

    # (a) edition-specific dating sensitivity: editions dated by a proxy shifted one year later
    proxy = ("PDE 2027", "PDE 2029", "PDE 2034")
    edx = {n: (dict(e, pub=e["pub"] + 1) if n in proxy else e) for n, e in ed.items()}
    sel = pairs(edx, R)
    d = np.array([x["d"] for x in sel])
    p(f"  (a) proxy-dated editions ({', '.join(proxy)}) shifted +1 year: n = {len(sel)}, "
      f"R<P {int(np.sum(d < 0))}/{len(sel)}, MAPD {np.mean(np.abs(d)):.1f} %, bias {np.mean(d):.1f} %")

    # (b) no-change benchmark in physical units, and with the 2013 value (all editions)
    Rb = dict(R); Rb[2013] = 15.983          # UNICA Feb 2022 table, same series as 2014-2016
    for lab, use in (("editions with R(pub-1) in 2014-2025 series", R), ("all editions, adding 2013 (15,983 GWh)", Rb)):
        bm = [x for x in pr if (x["pub"] - 1) in use]
        nc = np.array([use[x["pub"] - 1] for x in bm]); Rv = np.array([x["R"] for x in bm]); Pv = np.array([x["P"] for x in bm])
        mape_p = np.mean(np.abs(Rv - Pv) / Pv) * 100; mape_n = np.mean(np.abs(Rv - nc) / nc) * 100
        mae_p = np.mean(np.abs(Rv - Pv)); mae_n = np.mean(np.abs(Rv - nc))
        p(f"  (b) {lab}: pairs {len(bm)}; MAPD plan {mape_p:.1f} % vs no-change {mape_n:.1f} %; "
          f"MAE plan {mae_p:.2f} TWh vs no-change {mae_n:.2f} TWh; no-change closer in absolute TWh in "
          f"{int(np.sum(np.abs(Rv - nc) < np.abs(Rv - Pv)))}/{len(bm)}")

    # (c) absolute accuracy at common leads, and a balanced panel of editions
    p("  (c) absolute deviation at a common lead vs publication year (descriptive OLS):")
    for h in (0, 1, 2, 3):
        q = [x for x in pr if x["h"] == h]
        s = stats.linregress([x["pub"] for x in q], [abs(x["d"]) for x in q])
        p(f"      h={h}: n={len(q)}, slope of |d| = {s.slope:+.2f} pp per publication year")
    full = [n for n in {x["edition"] for x in pr} if all(any(x["edition"] == n and x["h"] == h for x in pr) for h in range(4))]
    p(f"      balanced panel ({len(full)} editions observed at every h = 0..3): MAPD by h = "
      + ", ".join(f"h{h} {np.mean([abs(x['d']) for x in pr if x['edition'] in full and x['h'] == h]):.1f} %" for h in range(4)))

    # (d) current plan: required growth from realised 2025 vs the largest realised growth over equal durations
    p("  (d) PDE 2035 growth required from realised 2025 vs largest realised CAGR over any window of equal length")
    p("      within 2014-2025 (L = years):")
    e35 = ed["PDE 2035"]["P"]
    ys = sorted(R)
    first_exceed = None
    for L in range(1, 11):
        req = cagr(R[2025], e35[2025 + L], L)
        wins = [(cagr(R[a], R[a + L], L), a) for a in ys if a + L in R]
        mx, a0 = max(wins) if wins else (float("nan"), None)
        flag = "exceeds" if (wins and req > mx) else ("no window" if not wins else "within")
        if flag == "exceeds" and first_exceed is None:
            first_exceed = L
        p(f"      L={L:>2}: required {req:5.2f} %/yr; max realised {mx:5.2f} %/yr"
          + (f" ({a0}-{a0 + L})" if a0 else "") + f"  -> {flag}")
    p(f"      required growth exceeds every realised window of equal length from L = {first_exceed}")
    p(f"      approved PDE 2035 CAGR over 2026-2035: {cagr(e35[2026], e35[2035], 9):.2f} %/yr; "
      f"NT 009 medium over 2026-2035: {cagr(ed['PDE 2035 NT009 medium']['P'][2026], ed['PDE 2035 NT009 medium']['P'][2035], 9):.2f} %/yr")

    # (e) band sensitivities: own h=9 errors for 2035; EPE 2014-2015 variant at h=0
    e9 = np.array([x["e"] for x in pr if x["h"] == 9])
    P35 = e35[2035] / H
    p(f"  (e) 2035 band using the {e9.size} observed h=9 errors: {P35 * np.exp(e9.min()):.2f}-{P35 * np.exp(e9.max()):.2f} GWmed")
    for v in ("base", "epe_2014_2015"):
        Rv = load_realised(v)
        e0 = np.array([x["e"] for x in pairs(ed, Rv) if x["h"] == 0])
        p(f"      h=0 p90 of proportional error R/P-1 ({v}): {(np.exp(np.percentile(e0, 90)) - 1) * 100:+.1f} %")

    # (f) cane volume vs export intensity, editions with published cane projections (PDE 2026, PDE 2027)
    cane_p = {}
    for r in csv.DictReader(open(DATA / "pde_cane_projections.csv", encoding="utf-8")):
        cane_p[(r["edition"], int(r["year"]))] = float(r["cane_mt"])
    cane_r = {}
    for r in csv.DictReader(open(DATA / "data_audit_table.csv", encoding="utf-8")):
        if r["series"] == "Sugarcane harvest":
            cane_r[int(r["year"][:4])] = float(r["value"])          # crop year 2023/24 -> 2023
    p("  (f) DECOMPOSITION ln(R/P) = ln(cane_R/cane_P) + ln(intensity_R/intensity_P); crop year YYYY/YY+1 mapped")
    p("      to calendar year YYYY (approximation). Intensity = grid export per tonne of cane (kWh/t).")
    sh = []
    for n in ("PDE 2026", "PDE 2027"):
        for y in sorted(cane_r):
            if (n, y) not in cane_p or y not in e_pairs_years(pr, n):
                continue
            x = [z for z in pr if z["edition"] == n and z["year"] == y][0]
            cP, cR = cane_p[(n, y)], cane_r[y]
            iP, iR = x["P"] * 1e3 / cP, x["R"] * 1e3 / cR        # TWh*1e3 / Mt = kWh/t
            lc, li = np.log(cR / cP), np.log(iR / iP)
            sh.append(lc / (lc + li))
            p(f"      {n} {y}: cane plan {cP:.1f} vs CONAB {cR:.1f} Mt ({(cR / cP - 1) * 100:+.1f} %); intensity plan "
              f"{iP:.1f} vs realised {iR:.1f} kWh/t ({(iR / iP - 1) * 100:+.1f} %); cane share of log error {lc / (lc + li) * 100:.0f} %")
    p(f"      cane share of the log error, range over these pairs: {min(sh) * 100:.0f}-{max(sh) * 100:.0f} %")


def e_pairs_years(pr, n):
    return {x["year"] for x in pr if x["edition"] == n}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--legacy", action="store_true")
    args = ap.parse_args()
    if args.legacy:
        import io
        buf = io.StringIO()
        legacy_report(buf)
        text = buf.getvalue()
        OUT.mkdir(exist_ok=True)
        (OUT / "metrics_output_legacy.txt").write_bytes(text.encode("ascii"))
        leg = WS / "legacy_v2" if (WS / "legacy_v2").exists() else WS / "inputs" / "Zenodo"
        ref = (leg / "metrics_output.txt").read_bytes()
        same = text.encode("ascii") == ref
        sys.stdout.write(text)
        print(f"\nSANITY TEST vs {leg.relative_to(WS).as_posix()}/metrics_output.txt: "
              f"{'PASS (byte-identical)' if same else 'FAIL'}", file=sys.stderr)
        sys.exit(0 if same else 1)
    ed = load_vintages()
    R = load_realised()
    lines = []
    p = lambda *a, **k: lines.append(" ".join(str(x) for x in a))
    p("reproduce_metrics.py v3 -- multi-edition ex-post evaluation of PDE bioelectricity projections")
    p(f"Inputs: data/pde_vintages.csv, data/realised_series_2014_2025.csv ; TWh = GWmed x {H}")
    p("")
    analyse(ed, R, p)
    sensitivity(ed, p)
    extras(ed, p)
    text = "\n".join(lines) + "\n"
    print(text, end="")
    OUT.mkdir(exist_ok=True)
    (OUT / "metrics_output.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
