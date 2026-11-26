import pymupdf
S='data/pde_sources/'
f=sys.argv[1]; p=int(sys.argv[2])
pg=pymupdf.open(S+f)[p-1]
for x in pg.get_drawings():
    fill=x.get('fill'); col=x.get('color')
    r=x['rect']
    print('fill',fill and tuple(round(c,3) for c in fill),'stroke',col and tuple(round(c,3) for c in col),'w',x.get('width'),'rect',tuple(round(v,2) for v in r),'nitems',len(x['items']), x.get('type'))
    if len(x['items'])>1 and len(x['items'])<60:
        for it in x['items']:
            if it[0]=='re': print('    re',tuple(round(v,2) for v in it[1]))
            elif it[0]=='qu': print('    qu',tuple(round(v,2) for v in it[1].rect))
            elif it[0]=='l': print('    l',round(it[1].x,2),round(it[1].y,2),round(it[2].x,2),round(it[2].y,2))
print('--- text spans')
for b in pg.get_text('dict')['blocks']:
    for l in b.get('lines',[]):
        for s in l['spans']:
            t=s['text'].strip()
            if t: print(repr(t),tuple(round(v,2) for v in s['bbox']))
