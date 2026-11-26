import sys, pymupdf, collections
S='data/pde_sources/'
charts=[('pde2030/relatorio.pdf',266),('pde2030/caderno_biocomb.pdf',13),('pde2031/relatorio.pdf',238),('pde2031/caderno_biocomb.pdf',12),
('pde2032/caderno_biocomb.pdf',13),('pde2034/relatorio.pdf',323),('pde2034/caderno_biocomb.pdf',17),('pde2035/relatorio_final.pdf',304),
('pde2035/caderno_biocomb.pdf',19),('pde2035/nt_sdb_009_2025.pdf',26),('pde2036/relatorio_sintese.pdf',134),('pde2036/caderno_biocomb.pdf',20)]
for f,p in charts:
    d=pymupdf.open(S+f); pg=d[p-1]
    dr=pg.get_drawings()
    fills=collections.Counter()
    for x in dr:
        if x.get('fill') is not None:
            fills[tuple(round(c,3) for c in x['fill'])]+=1
    imgs=pg.get_image_info()
    print('=====',f,p,'size',pg.rect,'ndraw',len(dr),'imgs',[(tuple(round(v) for v in i['bbox']),i['width'],i['height']) for i in imgs])
    print(' fills',fills.most_common(8))
    t=pg.get_text()
    import re
    print(' text:', ' | '.join(l.strip() for l in t.splitlines() if re.search(r'(Gr[aá]f|Figura|hist|Potencial|GW|^\s*\d[\d,\.]*\s*$|20\d\d)',l))[:900])
