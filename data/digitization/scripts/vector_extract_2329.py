"""Vector extraction of the 'curva baseada no historico' bars from PDE chart pages.
usage: python -I vector_extract_2329.py <rel_pdf> <page1based> [clip y0 y1]
Prints JSON with calibration and bar values."""
import sys, json, re
import pymupdf, numpy as np
B='data/pde_sources/'
f,p=sys.argv[1],int(sys.argv[2])
pg=pymupdf.open(B+f)[p-1]
spans=[s for b in pg.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text'].strip()]
leg=[s for s in spans if re.search(r'hist[óo]rico',s['text'],re.I) and re.search(r'curva',s['text'],re.I) and len(s['text'])<60]
assert len(leg)==1, [s['text'] for s in leg]
leg=leg[0]; lb=pymupdf.Rect(leg['bbox']); ly=(lb.y0+lb.y1)/2
drs=pg.get_drawings()
def subpaths(d):
    """bounding boxes of the sub-paths of a drawing (rects, quads, connected line/curve chains)"""
    out=[]; cur=None; last=None
    for it in d['items']:
        k=it[0]
        if k=='re': out.append(pymupdf.Rect(it[1])); cur=None; last=None; continue
        if k=='qu': out.append(it[1].rect); cur=None; last=None; continue
        pts=[q for q in it[1:] if isinstance(q,pymupdf.Point)]
        if cur is not None and last is not None and abs(pts[0].x-last.x)<0.05 and abs(pts[0].y-last.y)<0.05:
            for q in pts: cur|=q
        else:
            if cur is not None: out.append(cur)
            cur=pymupdf.Rect(pts[0],pts[0])
            for q in pts: cur|=q
        last=pts[-1]
    if cur is not None: out.append(cur)
    return out

# legend swatch: filled drawing whose rect is left of the legend text, vertically centred on it
sw=[d for d in drs if d.get('fill') and d['rect'].x1<=lb.x0+1 and lb.x0-d['rect'].x1<15 and abs((d['rect'].y0+d['rect'].y1)/2-ly)<4 and d['rect'].width>5]
assert sw, 'no swatch'
sw=min(sw,key=lambda d: lb.x0-d['rect'].x1)
col=tuple(round(c,3) for c in sw['fill'])
# year labels
years=[s for s in spans if re.fullmatch(r'\s*(19|20)\d\d\s*',s['text'])]
ymax_year=max(s['bbox'][3] for s in years)
yl=[(int(s['text']),(s['bbox'][0]+s['bbox'][2])/2,s['bbox'][1]) for s in years]
# keep the row of year labels (most common y)
from collections import Counter
rowy=Counter(round(t[2]) for t in yl).most_common(1)[0][0]
yl=sorted([t for t in yl if abs(t[2]-rowy)<2])
# bars of the series colour (exclude the swatch)
bars=[]
for d in drs:
    if d is sw or not d.get('fill'): continue
    if tuple(round(c,3) for c in d['fill'])!=col: continue
    for r in subpaths(d):
        if r.height>0.5 and r.width>3 and r.y1<rowy: bars.append(r)
bars.sort(key=lambda r:r.x0)
base=np.median([r.y1 for r in bars])
# plot x range
xmin=min(r.x0 for r in bars)-40; xmax=max(r.x1 for r in bars)+40
# tick labels: numeric spans left of first bar, within plot y range
ticks=[s for s in spans if re.fullmatch(r'\s*\d+([.,]\d+)?\s*',s['text']) and s['bbox'][2]<min(r.x0 for r in bars)-3 and s['bbox'][1]<rowy-2 and s['bbox'][0]>xmin-30]
ticks=[(float(s['text'].strip().replace(',','.')),(s['bbox'][1]+s['bbox'][3])/2) for s in ticks]
# gridlines: horizontal grey lines/thin rects spanning > 50% of the bar extent
span=max(r.x1 for r in bars)-min(r.x0 for r in bars)
grid=[]
for d in drs:
    c=d.get('color') if d['type']=='s' else d.get('fill')
    if not c or not (abs(c[0]-c[1])<0.02 and abs(c[1]-c[2])<0.02 and 0.2<c[0]<0.95): continue
    for r in subpaths(d):
        if r.height<1.5 and r.width>0.5*span: grid.append((r.y0+r.y1)/2)
grid=sorted(set(round(g,3) for g in grid))
# match ticks to gridlines
cal=[]
for v,ty in ticks:
    g=min(grid,key=lambda g:abs(g-ty)) if grid else None
    if g is not None and abs(g-ty)<4: cal.append((v,g,ty))
cal.sort()
V=np.array([c[0] for c in cal]); Y=np.array([c[1] for c in cal])
b,a=np.polyfit(Y,V,1)   # value = a + b*y
resid=V-(a+b*Y)
out={'file':f,'page':p,'legend':leg['text'],'colour':col,'year_labels':[t[0] for t in yl],
 'calibration':[{'tick':c[0],'grid_y':c[1],'label_y':round(c[2],2)} for c in cal],
 'slope_gw_per_pt':b,'intercept':a,'cal_max_abs_resid':float(np.abs(resid).max()),
 'baseline_y':float(base),'value_at_baseline':float(a+b*base),'bars':[]}
for r in bars:
    xc=(r.x0+r.x1)/2
    yr=min(yl,key=lambda t:abs(t[1]-xc))
    out['bars'].append({'year':yr[0],'dx_to_label':round(xc-yr[1],2),'x0':round(r.x0,2),'x1':round(r.x1,2),'top_y':round(r.y0,3),'bottom_y':round(r.y1,3),
        'value':round(float(a+b*r.y0),4),'value_from_bar_height':round(float(-b*(r.y1-r.y0)),4)})
# data labels in the series' label colour region: report all small numeric labels with comma
out['data_labels']=[{'text':s['text'].strip(),'bbox':[round(v,2) for v in s['bbox']],'color':hex(s['color'])} for s in spans if re.fullmatch(r'\s*\d+,\d\s*',s['text']) and s['bbox'][1]<rowy]
print(json.dumps(out,indent=1,ensure_ascii=False))
