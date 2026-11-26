import pymupdf, numpy as np
d=pymupdf.open('data/pde_sources/pde2035/relatorio_final.pdf'); pg=d[303]
info=[i for i in pg.get_image_info(xrefs=True) if i['width']==832][0]
pix=pymupdf.Pixmap(d,info['xref'])
a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3].astype(int)
for y in range(340,350): print(y, a[y,117], a[y,150], a[y,300])
for y in range(186,193): print(y, a[y,773], a[y,760])
for y in range(233,240): print(y, a[y,117])
# tick label columns: print dark extent per cluster
g=a.mean(axis=2)
for (y0,y1) in [(22,37),(67,82),(112,127),(157,172),(202,217),(248,263),(293,308),(338,353)]:
    sub=g[y0-2:y1+3,30:81]<140
    rows=np.where(sub.any(axis=1))[0]+y0-2
    # digit-only rows: exclude comma by using leftmost digit columns
    cols=np.where(sub.any(axis=0))[0]+30
    first=g[y0-2:y1+3,cols[0]:cols[0]+7]<140
    r1=np.where(first.any(axis=1))[0]+y0-2
    print((y0,y1), 'rows',rows.min(),rows.max(),'firstdigit rows',r1.min(),r1.max(),'cols',cols.min(),cols.max())
