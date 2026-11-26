"""Extract 'curva baseada no historico' bar values from EPE PDE charts, editions 2030-2036.

Run: python -I extract_2030_2036.py <out_json>
Reads PDFs from pde_sources (data only). Writes a JSON with per-chart results.
"""
import sys
import json, re
import numpy as np
import pymupdf

SRC = 'data/pde_sources/'
NUM = re.compile(r'^\d+([.,]\d+)?$')


def num(t):
    return float(t.replace(',', '.'))


def spans(pg):
    out = []
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].strip()
                if t:
                    out.append((t, pymupdf.Rect(s['bbox'])))
    return out


def close(c, ref, tol=0.01):
    return c is not None and all(abs(a - b) <= tol for a, b in zip(c, ref))


def fit_ticks(pairs):
    """pairs: list of (value, y). returns slope (pt per unit, y decreases upward => negative), intercept, residuals in value units"""
    v = np.array([p[0] for p in pairs]); y = np.array([p[1] for p in pairs])
    b, a = np.polyfit(v, y, 1)
    res = (y - (a + b * v)) / abs(b)
    return float(b), float(a), [float(r) for r in res]


def tick_labels(sp, region):
    """numeric spans inside region (Rect) -> (value, ycentre)"""
    out = []
    for t, r in sp:
        if NUM.match(t) and region.contains(r):
            out.append((num(t), (r.y0 + r.y1) / 2))
    return sorted(out)


def year_labels(sp, region):
    out = []
    for t, r in sp:
        if region.intersects(r):
            for k, m in enumerate(re.finditer(r'20\d\d', t)):
                pass
            ys = re.findall(r'20\d\d', t)
            if len(ys) == 1 and t == ys[0]:
                out.append((int(t), (r.x0 + r.x1) / 2))
            elif len(ys) > 1:  # several years in one span: distribute evenly
                w = (r.x1 - r.x0) / len(ys)
                for i, yy in enumerate(ys):
                    out.append((int(yy), r.x0 + w * (i + 0.5)))
    return sorted(out, key=lambda z: z[1])


def vector_bars(pg, fill, region):
    bars = []
    for d in pg.get_drawings():
        if close(d.get('fill'), fill) and region.intersects(d['rect']):
            for it in d['items']:
                if it[0] == 're':
                    r = it[1]
                    if r.width > 3 and r.height > 0.5 and region.contains(r):
                        bars.append(r)
    return sorted(bars, key=lambda r: r.x0)


def markers(pg, stroke_or_fill, region, size=(4, 12)):
    out = []
    for d in pg.get_drawings():
        r = d['rect']
        if size[0] <= r.width <= size[1] and abs(r.width - r.height) < 0.5 and region.contains(r):
            if close(d.get('color'), stroke_or_fill) or close(d.get('fill'), stroke_or_fill):
                out.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return sorted(out)


def render_gray(pg, clip, dpi):
    pix = pg.get_pixmap(dpi=dpi, clip=clip, alpha=False)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n).astype(float)
    return a[:, :, :3]


def edge_from_profile(p, frac):
    """p: profile (signal high inside bar), scanning from top; return sub-pixel row where p crosses frac*L
    L = median of p over the lower 60% of rows that are inside the bar."""
    inside = np.where(p > 0.3 * np.nanmax(p))[0]
    top0 = inside[0]
    L = np.median(p[top0 + 10: len(p) - 5]) if len(p) - 5 > top0 + 10 else np.max(p)
    thr = frac * L
    i = np.argmax(p > thr)
    if i == 0:
        return float(i), L
    # linear interpolation between i-1 and i
    y0, y1 = p[i - 1], p[i]
    return float(i - 1 + (thr - y0) / (y1 - y0)), L


RESULTS = {}


def calib_from_labels(sp, region, baseline_y, vmin=0.0):
    pairs = tick_labels(sp, region)
    b, a, res = fit_ticks(pairs)
    # intercept check: where label fit puts vmin vs baseline
    return dict(slope_pt_per_unit=b, fit_intercept_y_at_vmin=a + b * vmin, baseline_y=baseline_y,
                label_offset_pt=(a + b * vmin) - baseline_y, tick_values=[p[0] for p in pairs],
                tick_y=[p[1] for p in pairs], tick_fit_resid_units=res, source='tick labels (text spans), slope by OLS; zero = bar base / axis line')


def calib_from_marks(marks_y, values, baseline_y):
    b, a, res = fit_ticks(list(zip(values, marks_y)))
    return dict(slope_pt_per_unit=b, fit_intercept_y_at_vmin=a + b * values[0], baseline_y=baseline_y,
                label_offset_pt=(a + b * values[0]) - baseline_y, tick_values=values, tick_y=marks_y,
                tick_fit_resid_units=res, source='axis tick marks (vector lines), slope by OLS; zero = bar base')


def do_vector(cid, f, page, fill, region, tick_region, pt_color, vmin=0.0, marks=None, series='hist', years_region=None):
    d = pymupdf.open(SRC + f); pg = d[page - 1]
    sp = spans(pg)
    bars = vector_bars(pg, fill, region)
    base = max(r.y1 for r in bars)
    if marks:
        cal = calib_from_marks(marks[0], marks[1], base)
    else:
        cal = calib_from_labels(sp, tick_region, base, vmin)
    s = abs(cal['slope_pt_per_unit'])
    yrs = year_labels(sp, years_region or region)
    vals = []
    for r in bars:
        cx = (r.x0 + r.x1) / 2
        yr = min(yrs, key=lambda z: abs(z[1] - cx))
        vals.append(dict(year=yr[0], x=cx, x0=r.x0, x1=r.x1, y_top=r.y1 - r.height, y_base=r.y1, value=vmin + (r.y1 - r.y0) / s,
                         value_raw_full=vmin + (r.y1 - r.y0) / s))
    pts = []
    if pt_color is not None:
        for (mx, my) in markers(pg, pt_color, region):
            yr = min(yrs, key=lambda z: abs(z[1] - mx))
            pts.append(dict(year=yr[0], x=mx, y=my, value=vmin + (base - my) / s))
    RESULTS[cid] = dict(file=f, page=page, method='chart_vector', calibration=cal, bars=vals, pt=pts,
                        years_axis=[y for y, _ in yrs])
    return RESULTS[cid]


def do_raster_overlay(cid, f, page, region, tick_region, baseline_y, pt_color, dpi=600, half=5.0, marks=None, years_region=None):
    """Bars embedded as image (pattern fill); ticks/labels/PT are vector. Render, detect bar tops (yellow)."""
    d = pymupdf.open(SRC + f); pg = d[page - 1]
    sp = spans(pg)
    if marks:
        cal = calib_from_marks(marks[0], marks[1], baseline_y)
    else:
        cal = calib_from_labels(sp, tick_region, baseline_y)
    s = abs(cal['slope_pt_per_unit'])
    yrs = year_labels(sp, years_region)
    img = render_gray(pg, region, dpi)
    k = 72.0 / dpi
    sig = img[:, :, 0] - img[:, :, 2]  # yellowness R-B
    vals = []
    for yr, cx in yrs:
        c0 = int(round((cx - half - region.x0) / k)); c1 = int(round((cx + half - region.x0) / k))
        # limit rows to above baseline
        rb = int(round((baseline_y - region.y0) / k)) - 3
        prof = np.median(sig[:rb, c0:c1], axis=1)
        # stripes: smooth with running max over 1 stripe period (~ 0.7pt) to get an envelope
        w = max(3, int(round(1.2 / k)))
        env = np.array([prof[max(0, i - w):i + 1].max() for i in range(len(prof))])
        # use the raw profile for the edge (first crossing from the top)
        e50, L = edge_from_profile(prof, 0.5)
        e25, _ = edge_from_profile(prof, 0.25)
        e75, _ = edge_from_profile(prof, 0.75)
        ytop = region.y0 + (e50 + 0.5) * k
        vals.append(dict(year=yr, x=cx, y_top=ytop, y_base=baseline_y, value=(baseline_y - ytop) / s,
                         edge_spread_units=abs((e25 - e75) * k) / s, interior_level=float(L)))
    pts = []
    if pt_color is not None:
        for (mx, my) in markers(pg, pt_color, region):
            yr = min(yrs, key=lambda z: abs(z[1] - mx))
            pts.append(dict(year=yr[0], x=mx, y=my, value=(baseline_y - my) / s))
    RESULTS[cid] = dict(file=f, page=page, method='chart_raster_digitized (bars are an embedded image; vector ticks/axis)',
                        calibration=cal, bars=vals, pt=pts, render_dpi=dpi, years_axis=[y for y, _ in yrs])
    return RESULTS[cid]


def do_full_raster_2035():
    """PDE 2035 Relatorio Final Fig 8-13: entire chart is one embedded RGB image (832x423)."""
    f = 'pde2035/relatorio_final.pdf'; page = 304
    d = pymupdf.open(SRC + f); pg = d[page - 1]
    info = [i for i in pg.get_image_info(xrefs=True) if i['width'] == 832][0]
    pix = pymupdf.Pixmap(d, info['xref'])
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n).astype(float)[:, :, :3]
    H, W = a.shape[:2]
    bb = pymupdf.Rect(info['bbox'])
    sx = bb.width / W; sy = bb.height / H
    gray = a.mean(axis=2)
    sat = a.max(axis=2) - a.min(axis=2)
    # bar mask: neutral gray ~127
    barmask = (np.abs(gray - 127) < 20) & (sat < 15)
    # find bar columns from a row near bottom of plot: choose the row with most bar pixels
    rowcount = barmask.sum(axis=1)
    rref = int(np.argmax(rowcount))
    cols = barmask[rref]
    runs = []
    inrun = False
    for x in range(W):
        if cols[x] and not inrun:
            x0 = x; inrun = True
        if not cols[x] and inrun:
            runs.append((x0, x - 1)); inrun = False
    runs = [r for r in runs if r[1] - r[0] > 15]
    # axis line: light gray horizontal line below bars; find first row below the bars where many pixels are non-white and not bar
    # bar bottoms
    bottoms = []
    for x0, x1 in runs:
        c = (x0 + x1) // 2
        col = barmask[:, c - 3:c + 4].all(axis=1)
        ys = np.where(col)[0]
        bottoms.append(ys.max())
    # top edge: scan downward (from the top of the image) for the first row in which >50% of the central columns
    # are bar-gray; the PT line/markers are green and the in-bar labels are white, so neither is bar-gray above the top.
    # Sub-pixel: partial coverage of the row just above from its gray level (anti-aliasing), coverage=(255-g)/(255-127).
    vals = []
    for (x0, x1), yb in zip(runs, bottoms):
        m = (x1 - x0) // 4
        cm = barmask[:yb + 1, x0 + m:x1 - m + 1].mean(axis=1)
        r = int(np.argmax(cm > 0.5))
        g_above = np.median(gray[r - 1, x0 + m:x1 - m + 1]); s_above = np.median(sat[r - 1, x0 + m:x1 - m + 1])
        cov = float(np.clip((255 - g_above) / (255 - 127), 0, 1)) if s_above < 15 else 0.0
        vals.append(dict(x_px=(x0 + x1) / 2, x0_px=x0, x1_px=x1, top_px=r - cov, bottom_px=yb + 1.0, cov_above=cov,
                         g_above=float(g_above)))
    # tick labels: dark text in the left strip (x < first bar start - margin)
    xl = runs[0][0] - 15
    dark = (gray[:, :xl] < 140)
    # the y-axis title "GW" is vertical text at far left; restrict to the label column: find columns with dark pixels distributed in many clusters
    rows = dark[:, max(0, xl - 40):xl].any(axis=1)
    clusters = []
    inr = False
    for y in range(H):
        if rows[y] and not inr:
            y0 = y; inr = True
        if not rows[y] and inr:
            clusters.append((y0, y - 1)); inr = False
    clusters = [c for c in clusters if 5 <= c[1] - c[0] <= 30]
    return dict(file=f, page=page, img_bbox=list(bb), W=W, H=H, sx=sx, sy=sy, runs=runs, bars=vals,
                label_clusters=clusters, xl=xl, rref=rref, a_shape=list(a.shape))


if __name__ == '__main__':
    out = sys.argv[1]
    R = pymupdf.Rect
    # ---------- PDE 2030 ----------
    do_raster_overlay('pde2030_rel', 'pde2030/relatorio.pdf', 266, R(112, 425, 512, 617.5), R(100, 425, 112, 625), 616.26,
                      (0.122, 0.286, 0.49), years_region=R(112, 620, 512, 635))
    do_raster_overlay('pde2030_cad', 'pde2030/caderno_biocomb.pdf', 13, R(76, 125, 602, 400.5), R(55, 120, 72, 412), 399.0,
                      (0.122, 0.286, 0.49), years_region=R(76, 408, 602, 426), marks=([399.0, 361.44, 324.0, 286.44, 249.0, 211.44, 174.0, 136.44], [0, 1, 2, 3, 4, 5, 6, 7]))
    # year labels for raster charts lie below the region; re-run year detection with extended region
    # ---------- PDE 2031 ----------
    do_raster_overlay('pde2031_rel', 'pde2031/relatorio.pdf', 238, R(112, 175, 515, 364.6), R(95, 170, 112, 375), 363.87,
                      (0.122, 0.286, 0.49), years_region=R(112, 370, 515, 388))
    do_vector('pde2031_cad', 'pde2031/caderno_biocomb.pdf', 12, (0.765, 0.839, 0.608), R(80, 120, 545, 415), R(55, 120, 75, 420),
              (0.953, 0.588, 0.286), years_region=R(80, 415, 545, 436))
    # ---------- PDE 2032 ----------
    do_vector('pde2032_cad', 'pde2032/caderno_biocomb.pdf', 13, (0.765, 0.839, 0.608), R(86, 160, 545, 405), R(60, 160, 80, 412),
              (1.0, 0.753, 0.0), years_region=R(86, 405, 545, 427))
    # ---------- PDE 2034 ----------
    do_vector('pde2034_rel', 'pde2034/relatorio.pdf', 323, (0.455, 0.455, 0.455), R(130, 130, 505, 309), R(110, 130, 125, 315),
              (0.361, 0.682, 0.431), years_region=R(130, 309, 505, 328))
    do_vector('pde2034_cad', 'pde2034/caderno_biocomb.pdf', 17, (0.455, 0.455, 0.455), R(550, 140, 915, 381), R(525, 140, 545, 390),
              (0.361, 0.682, 0.431), years_region=R(550, 381, 915, 407))
    # ---------- PDE 2035 ----------
    do_vector('pde2035_cad', 'pde2035/caderno_biocomb.pdf', 19, (0.498, 0.498, 0.498), R(552, 158, 915, 372), R(530, 158, 548, 380),
              (0.0, 0.69, 0.314), years_region=R(552, 372, 915, 391))
    for cid, fill in [('pde2035_nt_baixo', (0.961, 0.78, 0.247)), ('pde2035_nt_medio', (0.361, 0.682, 0.431)),
                      ('pde2035_nt_alto', (0.0, 0.125, 0.376)), ('pde2035_nt_2026grey', (0.851, 0.851, 0.851))]:
        do_vector(cid, 'pde2035/nt_sdb_009_2025.pdf', 26, fill, R(143, 205, 523, 353), None, None, vmin=2.0,
                  marks=([352.53, 304.56, 256.56, 208.63], [2.0, 3.0, 4.0, 5.0]), years_region=R(143, 355, 523, 372))
    RESULTS['pde2035_rel_raw'] = do_full_raster_2035()
    # ---------- PDE 2036 ----------
    do_vector('pde2036_sint', 'pde2036/relatorio_sintese.pdf', 134, (0.753, 0.439, 0.357), R(90, 592, 522, 658), None,
              (0.047, 0.137, 0.251), marks=([657.17, 627.24, 597.32], [0.0, 5.0, 10.0]), years_region=R(90, 658, 522, 675))
    do_vector('pde2036_cad', 'pde2036/caderno_biocomb.pdf', 20, (0.498, 0.498, 0.498), R(500, 150, 900, 426), R(480, 150, 498, 432),
              (0.361, 0.682, 0.431), years_region=R(500, 426, 900, 445))
    json.dump(RESULTS, open(out, 'w'), indent=1, default=float)
    for k, v in RESULTS.items():
        if 'bars' in v and v.get('method'):
            print(k, 'slope', round(v['calibration']['slope_pt_per_unit'], 3), 'lbl_off', round(v['calibration']['label_offset_pt'], 2),
                  'tick_resid_max', round(max(abs(x) for x in v['calibration']['tick_fit_resid_units']), 4))
            print('   hist', [(b['year'], round(b['value'], 3)) for b in v['bars']])
            if v['pt']:
                print('   PT  ', [(p['year'], round(p['value'], 3)) for p in v['pt']])
