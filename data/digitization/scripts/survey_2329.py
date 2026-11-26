import pymupdf, sys
B='data/pde_sources/'
items=[('pde2023/relatorio_final.pdf',291),('pde2024/relatorio_final.pdf',367),('pde2026/cap8_texto.pdf',14),('pde2027/cap08_texto.pdf',13),('pde2029/cap08.pdf',13)]
for f,p in items:
    d=pymupdf.open(B+f); pg=d[p-1]
    dr=pg.get_drawings(); im=pg.get_images(full=True)
    print('==',f,p,'pages',d.page_count,'drawings',len(dr),'images',len(im))
    for i in im: print('  img',i[:4], pg.get_image_rects(i[0]))
    t=pg.get_text()
    import re
    idx=t.find('Gr')
    print('  text snippet:', [l for l in t.splitlines() if 'GW' in l or 'Gráf' in l or 'histór' in l.lower()][:10])
for f in ['pde2026/cap8_graficos.pdf','pde2027/cap08_graficos.pdf','pde2029/cap08_graficos.pdf']:
    d=pymupdf.open(B+f); print('==',f,d.page_count)
    for i,pg in enumerate(d):
        t=pg.get_text().replace('\n',' | ')[:200]
        print(' p',i+1,len(pg.get_drawings()),len(pg.get_images()),t)
