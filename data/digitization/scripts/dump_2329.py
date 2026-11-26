import pymupdf
B='data/pde_sources/'
f,p=sys.argv[1],int(sys.argv[2])
pg=pymupdf.open(B+f)[p-1]
for i,d in enumerate(pg.get_drawings()):
    items=[(it[0],) + tuple(round(v,2) for v in (it[1] if it[0]=='re' else (it[1].x,it[1].y,it[2].x,it[2].y) if it[0]=='l' else (0,))) if it[0] in('re','l') else (it[0],) for it in d['items']]
    print(i,d['type'],'fill',tuple(round(c,3) for c in d['fill']) if d.get('fill') else None,'col',tuple(round(c,3) for c in d['color']) if d.get('color') else None,'w',d.get('width'),'rect',tuple(round(v,2) for v in d['rect']),len(items),items[:3])
print('--- text')
for b in pg.get_text('dict')['blocks']:
    for l in b.get('lines',[]):
        for s in l['spans']:
            if s['text'].strip(): print(repr(s['text']),tuple(round(v,2) for v in s['bbox']),hex(s['color']))
