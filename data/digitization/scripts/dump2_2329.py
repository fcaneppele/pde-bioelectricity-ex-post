import pymupdf
B='data/pde_sources/'
f,p=sys.argv[1],int(sys.argv[2])
y0,y1=float(sys.argv[3]),float(sys.argv[4])
pg=pymupdf.open(B+f)[p-1]
for i,d in enumerate(pg.get_drawings()):
    r=d['rect']
    if r.y1<y0 or r.y0>y1: continue
    c=d.get('fill') or d.get('color')
    res=[]
    for it in d['items']:
        if it[0]=='re': res.append(('re',)+tuple(round(v,2) for v in it[1]))
        elif it[0]=='l': res.append(('l',round(it[1].x,2),round(it[1].y,2),round(it[2].x,2),round(it[2].y,2)))
        else: res.append(it[0])
    ncurve=sum(1 for x in res if x=='c')
    res=[x for x in res if x!='c']
    print(i,d['type'],tuple(round(v,3) for v in c) if c else None,'w',d.get('width'),'rect',tuple(round(v,1) for v in r),'n',len(res),'curves',ncurve, res[:14] if len(res)<=14 else res[:6]+['...'])
print('--- text')
for b in pg.get_text('dict')['blocks']:
    for l in b.get('lines',[]):
        for s in l['spans']:
            if s['text'].strip() and y0<=s['bbox'][1]<=y1: print(repr(s['text']),tuple(round(v,2) for v in s['bbox']),hex(s['color']))
