"""Build vintages_2030_2036.csv and overlay check images from extract_2030_2036.py results.
Run: python -I finalize_2030_2036.py <res.json>
"""
import sys
import json, csv
import numpy as np
import pymupdf
from PIL import Image

SRC = 'data/pde_sources/'
OUT = 'data/digitization/'
R = json.load(open(sys.argv[1]))

# ---------------- PDE 2035 report (full raster) -> values ----------------
raw = R['pde2035_rel_raw']
# tick label glyph centres (first digit rows, pixel-edge coords): labels 7,0 ... 0,0
tick_px = {7: (22 + 36) / 2, 6: (67 + 81) / 2, 5: (112 + 126) / 2, 4: (157 + 171) / 2, 3: (202 + 216) / 2,
           2: (248 + 262) / 2, 1: (293 + 307) / 2, 0: (338 + 352) / 2}
v = np.array(sorted(tick_px)); y = np.array([tick_px[k] for k in v])
b, a = np.polyfit(v, y, 1)
tick_res = (y - (a + b * v)) / abs(b)
ZERO_PX = 345.5  # bar fill ends at row 344 (edge 345.0); 2-px axis line rows 345-346 (centre 346.0) -> midpoint, +-0.5 px
s35 = abs(b)
bb = raw['img_bbox']; sx = raw['sx']; sy = raw['sy']
rel35 = []
for i, br in enumerate(raw['bars']):
    val = (ZERO_PX - br['top_px']) / s35
    rel35.append(dict(year=2025 + i, value=val, y_top=bb[1] + br['top_px'] * sy, y_base=bb[1] + ZERO_PX * sy,
                      x=bb[0] + br['x_px'] * sx, x0=bb[0] + br['x0_px'] * sx, x1=bb[0] + (br['x1_px'] + 1) * sx))
R['pde2035_rel'] = dict(file='pde2035/relatorio_final.pdf', page=304, method='chart_raster_digitized (whole figure is an embedded 832x423 RGB image)',
                        bars=rel35, pt=[], calibration=dict(slope_px_per_unit=float(b), zero_px=ZERO_PX,
                                                            tick_fit_resid_units=[float(t) for t in tick_res],
                                                            px_per_pt=1 / sy))
print('2035 rel slope px/unit', b, 'tick resid', np.round(tick_res, 4))
print('2035 rel', [(r['year'], round(r['value'], 3)) for r in rel35])

# ---------------- labels (printed) ----------------
LBL = {
    'pde2030_rel': ({2021: 2.7, 2030: 4.2}, {2021: 5.3, 2030: 6.5}),
    'pde2030_cad': ({2021: 2.7, 2030: 4.2}, {2021: 5.3, 2030: 6.5}),
    'pde2031_rel': ({2021: 2.6, 2031: 4.1}, {2021: 5.2, 2031: 6.2}),
    'pde2031_cad': ({2021: 2.6, 2031: 4.1}, {2021: 5.2, 2031: 6.2}),
    'pde2032_cad': ({2022: 2.5, 2032: 4.1}, {2022: 4.6, 2032: 6.0}),
    'pde2034_rel': ({2024: 2.7, 2034: 3.9}, {2024: 5.2, 2034: 5.8}),
    'pde2034_cad': ({2024: 2.7, 2034: 3.9}, {2024: 5.2, 2034: 5.8}),
    'pde2035_rel': ({2025: 2.4, 2035: 3.4}, {}),
    'pde2035_cad': ({2025: 2.4, 2035: 3.4}, {2025: 5.3, 2035: 5.9}),
    'pde2035_nt_alto': ({2035: 4.2}, {}),
    'pde2035_nt_medio': ({2035: 4.0}, {}),
    'pde2035_nt_baixo': ({2035: 3.8}, {}),
    'pde2035_nt_2026grey': ({2026: 2.9}, {}),
    'pde2036_sint': ({2026: 2.8, 2028: 3.0, 2030: 3.2, 2032: 3.4, 2034: 3.7, 2036: 4.0},
                     {2026: 5.4, 2028: 5.5, 2030: 5.6, 2032: 5.6, 2034: 5.7, 2036: 5.8}),
    'pde2036_cad': ({2026: 2.8, 2036: 4.0}, {2026: 5.4, 2036: 5.8}),
}


def val(cid, yr):
    for bar in R[cid]['bars']:
        if bar['year'] == yr:
            return bar['value']
    return None


resid = {}
for cid, (lh, lp) in LBL.items():
    rr = []
    for yr, lab in lh.items():
        rr.append(('hist', yr, lab, round(val(cid, yr), 4), round(val(cid, yr) - lab, 4)))
    for yr, lab in lp.items():
        pv = [p['value'] for p in R[cid]['pt'] if p['year'] == yr][0]
        rr.append(('PT', yr, lab, round(pv, 4), round(pv - lab, 4)))
    resid[cid] = rr
    print(cid, rr)

# ---------------- CSV ----------------
META = {
    'PDE2030': dict(cid='pde2030_rel', check='pde2030_cad', pub=2021, src='pde_sources/pde2030/relatorio.pdf', pdf=266, impr=260,
                    fig='Grafico 8-7', type='chart_raster_digitized', unc=0.02,
                    method='bars are an embedded pattern image: rendered 600 dpi, top edge = 50% of interior R-B (yellow) level, central 10 pt of each bar; y scale from vector tick labels 0-7 (OLS); zero = vector axis line y=616.26',
                    xname='caderno slide 13 (raster, vector tick marks)'),
    'PDE2031': dict(cid='pde2031_rel', check='pde2031_cad', pub=2022, src='pde_sources/pde2031/relatorio.pdf', pdf=238, impr=238,
                    fig='Grafico 8-7', type='chart_raster_digitized', unc=0.02,
                    method='bars are an embedded pattern image: rendered 600 dpi, top edge = 50% of interior R-B (yellow) level, central 10 pt of each bar; y scale from vector tick labels 0-7 (OLS); zero = vector axis line y=363.87',
                    xname='caderno slide 12 (vector)'),
    'PDE2032': dict(cid='pde2032_cad', check=None, pub=2022, src='pde_sources/pde2032/caderno_biocomb.pdf', pdf=13, impr=13,
                    fig='slide 13 (caderno Oferta de Biocombustiveis)', type='chart_vector', unc=0.01,
                    method='pymupdf get_drawings: bar rects fill (0.765,0.839,0.608); y scale from tick labels 0-7 (OLS); zero = bar base', xname=None),
    'PDE2034': dict(cid='pde2034_rel', check='pde2034_cad', pub=2024, src='pde_sources/pde2034/relatorio.pdf', pdf=323, impr=323,
                    fig='Figura 8-12', type='chart_vector', unc=0.01,
                    method='pymupdf get_drawings: bar rects fill (0.455,0.455,0.455); y scale from tick labels 0-7 (OLS); zero = bar base',
                    xname='caderno slide 17 (vector)'),
    'PDE2035': dict(cid='pde2035_rel', check='pde2035_cad', pub=2026, src='pde_sources/pde2035/relatorio_final.pdf', pdf=304, impr=304,
                    fig='Figura 8-13', type='chart_raster_digitized', unc=0.02,
                    method='whole figure is an embedded 832x423 image (2.08 px/pt); gray (127) bar top rows in native pixels; scale from glyph centres of raster tick labels 0,0-7,0 (45.14 px/unit); zero = 345.5 px (between bar end and axis-line centre)',
                    xname='caderno slide 19 (vector)'),
    'PDE2036': dict(cid='pde2036_cad', check='pde2036_sint', pub=2026, src='pde_sources/pde2036/caderno_biocomb.pdf', pdf=20, impr=20,
                    fig='slide 20 (caderno Biocombustiveis e Combustiveis Sinteticos)', type='chart_vector', unc=0.01,
                    method='pymupdf get_drawings: bar rects fill (0.498,0.498,0.498); y scale from tick labels 0-7 (OLS); zero = axis line/bar base',
                    xname='Relatorio Sintese Fig. 3-50, PDF/impr. 134 (vector, biennial)'),
}
TEXT = {
    'PDE2030': 'text (PDF 266): PT 6,5 GWmedios in 2030, "quase 2,3 GWmedios maior" than the historical curve',
    'PDE2031': 'text (impr. 237): PT 6,2 GWmedios in 2031, 2,1 GWmedios above the historical curve',
    'PDE2034': 'text (impr. 322): PT 5,8 GWmed in 2034, 1,9 GWmed above the historical curve',
    'PDE2035': 'text (impr. 304): PT 5,9 GWmed in 2035, 2,5 GWmed above the historical curve',
}
LABEL_SRC = {'PDE2036': 'pde2036_sint'}  # 2036: biennial labels printed in the Sintese

rows = []
for ed, m in META.items():
    cid = m['cid']
    lh = dict(LBL[cid][0])
    if ed == 'PDE2036':
        lh = dict(LBL['pde2036_sint'][0])
    for bar in R[cid]['bars']:
        yr = bar['year']; v = bar['value']
        notes = []
        typ = m['type']; value = round(v, 3)
        if yr in lh:
            typ = 'chart_label'
            value = lh[yr]
            notes.append(f'printed label {lh[yr]}; extracted {v:.3f} (residual {v - lh[yr]:+.3f})')
        if m['check']:
            cv = val(m['check'], yr)
            if cv is not None:
                notes.append(f"cross-check {m['xname']}: {cv:.3f} (diff {v - cv:+.3f})")
        if ed == 'PDE2036':
            sv = val('pde2036_sint', yr)
            if sv is not None and yr in lh:
                notes[-1] = f"Sintese Fig. 3-50 label {lh[yr]}; Sintese bar extracted {sv:.3f}; caderno slide 20 bar extracted {v:.3f} (residual vs label {v - lh[yr]:+.3f})"
                if yr in (2026, 2036):
                    notes.append('caderno also prints this label')
        if ed in TEXT and yr == int(ed[3:]):
            notes.append(TEXT[ed])
        if ed == 'PDE2035':
            nt = {k: val('pde2035_nt_' + k, yr) for k in ('alto', 'medio', 'baixo')}
            if yr == 2026:
                nt = {k: val('pde2035_nt_2026grey', 2026) for k in nt}
            if nt['alto'] is not None:
                notes.append('NT 009/2025 Graf.14 alto/medio/baixo: ' + '/'.join(f'{nt[k]:.3f}' for k in ('alto', 'medio', 'baixo')))
            if yr == 2025:
                notes.append('base year 2025 shown as estimate in the chart')
        rows.append(dict(edition=ed, publication_year=m['pub'], target_year=yr, value_gwmed=value,
                         value_twh=f'{value * 8.76:.3f}', type=typ, source_file=m['src'], pdf_page=m['pdf'],
                         printed_page=m['impr'], figure=m['fig'], method=m['method'], uncertainty_gwmed=m['unc'] if typ != 'chart_label' else 0.05,
                         notes='; '.join(notes)))

# NT 009/2025 scenarios
for k in ('alto', 'medio', 'baixo'):
    series = [dict(year=2026, value=val('pde2035_nt_2026grey', 2026), grey=True)] + \
             [dict(year=b_['year'], value=b_['value'], grey=False) for b_ in R['pde2035_nt_' + k]['bars']]
    lab = LBL['pde2035_nt_' + k][0]
    for s_ in series:
        yr = s_['year']; v = s_['value']; notes = []
        typ = 'chart_vector'; value = round(v, 3)
        if yr == 2026:
            typ = 'chart_label'; value = 2.9
            notes.append(f'printed label 2,9 (single gray bar common to all scenarios, drawn 3x); extracted {v:.3f} (residual {v - 2.9:+.3f})')
        if yr in lab:
            typ = 'chart_label'; value = lab[yr]
            notes.append(f'printed label {lab[yr]}; extracted {v:.3f} (residual {v - lab[yr]:+.3f}); text impr. 19: 4,2/4,0/3,8 GWm in 2035 (alto/medio/baixo)')
        notes.append('y axis starts at 2,0 GWm (not zero)')
        rows.append(dict(edition=f'PDE2035_NT009_{k}', publication_year=2025, target_year=yr, value_gwmed=value,
                         value_twh=f'{value * 8.76:.3f}', type=typ, source_file='pde_sources/pde2035/nt_sdb_009_2025.pdf', pdf_page=26,
                         printed_page=19, figure='Grafico 14 (NT EPE/DPG/SDB/009/2025)',
                         method='pymupdf get_drawings: bar rects by scenario fill (baixo 0.961,0.780,0.247; medio 0.361,0.682,0.431; alto 0.0,0.125,0.376; 2026 gray 0.851); y scale from vector tick marks 2,0-5,0; base = 2,0',
                         uncertainty_gwmed=0.01 if typ != 'chart_label' else 0.05, notes='; '.join(notes)))

with open(OUT + 'vintages_2030_2036.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print('rows', len(rows))

# ---------------- overlays ----------------
CLIPS = {
    'pde2030_rel': ('pde2030/relatorio.pdf', 266, (78, 400, 520, 662)),
    'pde2030_cad': ('pde2030/caderno_biocomb.pdf', 13, (26, 110, 610, 455)),
    'pde2031_rel': ('pde2031/relatorio.pdf', 238, (73, 160, 521, 416)),
    'pde2031_cad': ('pde2031/caderno_biocomb.pdf', 12, (30, 110, 560, 460)),
    'pde2032_cad': ('pde2032/caderno_biocomb.pdf', 13, (39, 120, 556, 458)),
    'pde2034_rel': ('pde2034/relatorio.pdf', 323, (88, 120, 514, 357)),
    'pde2034_cad': ('pde2034/caderno_biocomb.pdf', 17, (499, 130, 922, 440)),
    'pde2035_rel': ('pde2035/relatorio_final.pdf', 304, (90, 440, 505, 665)),
    'pde2035_cad': ('pde2035/caderno_biocomb.pdf', 19, (506, 150, 922, 420)),
    'pde2035_nt': ('pde2035/nt_sdb_009_2025.pdf', 26, (92, 190, 534, 402)),
    'pde2036_sint': ('pde2036/relatorio_sintese.pdf', 134, (70, 575, 525, 685)),
    'pde2036_cad': ('pde2036/caderno_biocomb.pdf', 20, (463, 105, 922, 486)),
}


def overlay(cid, series_ids, title):
    f, p, clip = CLIPS[cid]
    d = pymupdf.open(SRC + f); pg = d[p - 1]
    for sid, col in series_ids:
        for bar in R[sid]['bars']:
            x0 = bar.get('x0', bar['x'] - 7); x1 = bar.get('x1', bar['x'] + 7)
            pg.draw_line((x0 - 2, bar['y_top']), (x1 + 2, bar['y_top']), color=col, width=0.6)
            pg.draw_line((bar['x'], bar['y_top']), (bar['x'], bar['y_base']), color=col, width=0.3, dashes='[1 1] 0')
            pg.insert_text((x0 - 2, bar['y_top'] - 1.5), f"{bar['value']:.2f}", fontsize=5, color=col)
        for pt in R[sid].get('pt', []):
            pg.draw_circle((pt['x'], pt['y']), 1.2, color=(1, 0, 1), width=0.5)
    cal = R[series_ids[0][0]]['calibration']
    if 'tick_y' in cal:
        for ty in cal['tick_y']:
            pg.draw_line((clip[0] + 1, ty), (clip[0] + 6, ty), color=(0, 0.4, 1), width=0.6)
    pg.insert_text((clip[0] + 2, clip[3] - 3), title, fontsize=6, color=(0.8, 0, 0))
    pix = pg.get_pixmap(dpi=220, clip=pymupdf.Rect(clip))
    return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)


def stack(imgs, out):
    W = max(i.width for i in imgs); H = sum(i.height for i in imgs) + 10 * (len(imgs) - 1)
    canvas = Image.new('RGB', (W, H), 'white'); yy = 0
    for i in imgs:
        canvas.paste(i, (0, yy)); yy += i.height + 10
    canvas.save(out)


RED = (0.85, 0, 0)
stack([overlay('pde2030_rel', [('pde2030_rel', RED)], 'PDE2030 Relatorio Graf. 8-7 (raster bars): red = extracted tops'),
       overlay('pde2030_cad', [('pde2030_cad', RED)], 'PDE2030 caderno slide 13 (cross-check)')], OUT + 'check_pde2030.png')
stack([overlay('pde2031_rel', [('pde2031_rel', RED)], 'PDE2031 Relatorio Graf. 8-7 (raster bars)'),
       overlay('pde2031_cad', [('pde2031_cad', RED)], 'PDE2031 caderno slide 12 (vector, cross-check)')], OUT + 'check_pde2031.png')
stack([overlay('pde2032_cad', [('pde2032_cad', RED)], 'PDE2032 caderno slide 13 (vector)')], OUT + 'check_pde2032.png')
stack([overlay('pde2034_rel', [('pde2034_rel', RED)], 'PDE2034 Relatorio Fig. 8-12 (vector)'),
       overlay('pde2034_cad', [('pde2034_cad', RED)], 'PDE2034 caderno slide 17 (vector, cross-check)')], OUT + 'check_pde2034.png')
stack([overlay('pde2035_rel', [('pde2035_rel', RED)], 'PDE2035 Relatorio Final Fig. 8-13 (full raster)'),
       overlay('pde2035_cad', [('pde2035_cad', RED)], 'PDE2035 caderno slide 19 (vector, cross-check)')], OUT + 'check_pde2035.png')
stack([overlay('pde2035_nt', [('pde2035_nt_baixo', (0.6, 0.3, 0)), ('pde2035_nt_medio', RED), ('pde2035_nt_alto', (0.9, 0, 0.6)),
                              ('pde2035_nt_2026grey', RED)], 'NT 009/2025 Graf. 14 (vector)')], OUT + 'check_pde2035_nt009.png')
stack([overlay('pde2036_cad', [('pde2036_cad', RED)], 'PDE2036 caderno slide 20 (vector)'),
       overlay('pde2036_sint', [('pde2036_sint', RED)], 'PDE2036 Relatorio Sintese Fig. 3-50 (vector, biennial)')], OUT + 'check_pde2036.png')
json.dump(dict(resid=resid, rel35=rel35), open(sys.argv[1].replace('.json', '_final.json'), 'w'), indent=1)
