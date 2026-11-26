"""Raster digitization of PDE 2023 Graf. 139 (embedded JPEG 588x328, native resolution).
usage: python -I raster_2023.py <png> <out_json>"""
import sys, json
import pymupdf, numpy as np
pix=pymupdf.Pixmap(sys.argv[1])
a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3].astype(float)
H,W,_=a.shape
R,G,Bc=a[:,:,0],a[:,:,1],a[:,:,2]
red=(R>140)&(G<130)&(Bc<130)&(R-G>60)
# bar column groups (red present in lower part)
colmask=red[230:258].sum(0)>15
groups=[];start=None
for x in range(W):
    if colmask[x] and start is None: start=x
    if not colmask[x] and start is not None: groups.append((start,x-1)); start=None
if start is not None: groups.append((start,W-1))
groups=[g for g in groups if g[1]-g[0]>8]
years=list(range(2014,2024)); assert len(groups)==10, groups
# gridlines: gap columns between bars (and right of first / left of last), darkness profile
gapcols=[]
for (g0,g1),(h0,h1) in zip(groups[:-1],groups[1:]):
    gapcols+=list(range(g1+6,h0-5))
gapcols=[x for x in gapcols if 60<x<W-10]
dark=255-a[:,gapcols,:].mean(2)   # rows x cols
prof=np.median(dark,axis=1)
peaks=[]
y=0
while y<H-1:
    if prof[y]>15:
        y1=y
        while y1+1<H and prof[y1+1]>15: y1+=1
        rows=np.arange(y,y1+1); w=prof[y:y1+1]
        sat=np.median((a[y:y1+1][:,gapcols,2]-a[y:y1+1][:,gapcols,1]).max(0))
        if sat<15: peaks.append(float(((rows+0.5)*w).sum()/w.sum()))   # grey only (ACR line is purple); centroid, pixel-centre convention
        else: print('skip coloured line at rows',y,y1,'B-G',sat)
        y=y1+1
    else: y+=1
peaks=[p for p in peaks if p<268]
print('grid centroids',[round(p,2) for p in peaks])
ticks=list(range(len(peaks)-1,-1,-1))   # top line = 9 ... bottom = 0
assert len(peaks)==10, len(peaks)
b,a0=np.polyfit(peaks,ticks,1); res=np.array(ticks)-(a0+b*np.array(peaks))
print('slope GW/px',b,'intercept',a0,'max|res|',abs(res).max())
out={'grid_px':peaks,'ticks':ticks,'slope':b,'intercept':a0,'cal_max_abs_resid':float(abs(res).max()),'bars':[]}
for yr,(g0,g1) in zip(years,groups):
    ests=[]
    for x in range(g0+2,g1-1):
        col=red[:,x]
        # topmost run of >=11 consecutive red rows below row 60
        r=60; top=None
        while r<262:
            if col[r]:
                r1=r
                while r1+1<H and col[r1+1]: r1+=1
                if r1-r+1>=11: top=r; break
                r=r1+1
            else: r+=1
        if top is None: continue
        above=a[top-4:top-2,x,1].mean()      # green channel well above edge
        if above<150: continue                # not clean green above: skip (text/marker)
        inside=a[top+2:top+6,x,1].mean()
        # partial-coverage fraction of the two transition rows top-1, top
        f=0.0
        for rr in (top-1,top):
            fr=(above-a[rr,x,1])/(above-inside); f+=min(max(fr,0),1)
        edge=(top+1)-f        # boundary in continuous pixel coords
        ests.append(edge)
    ests=np.array(ests)
    e=float(np.median(ests))
    out['bars'].append({'year':yr,'x0':g0,'x1':g1,'n_cols':len(ests),'edge_px':e,'edge_px_iqr':float(np.subtract(*np.percentile(ests,[75,25]))),
        'value':float(a0+b*e)})
    print(yr,(g0,g1),len(ests),round(e,2),round(float(np.subtract(*np.percentile(ests,[75,25]))),2),round(float(a0+b*e),3))
json.dump(out,open(sys.argv[2],'w'),indent=1)
