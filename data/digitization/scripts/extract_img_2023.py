import pymupdf
d=pymupdf.open('data/pde_sources/pde2023/relatorio_final.pdf'); pg=d[290]
x=pg.get_images(full=True)[0]
info=d.extract_image(x[0]); print(info['ext'],info['width'],info['height'],info.get('colorspace'),info.get('bpc'), 'smask',x[1])
pix=pymupdf.Pixmap(d,x[0])
if pix.n-pix.alpha>3: pix=pymupdf.Pixmap(pymupdf.csRGB,pix)
pix.save(sys.argv[1]+'/pde2023_img.png')
pg.get_pixmap(dpi=200,clip=pymupdf.Rect(40,140,560,440)).save(sys.argv[1]+'/pde2023_page200.png')
print([ (b['bbox'],b.get('lines') and ''.join(s['text'] for l in b['lines'] for s in l['spans'])) for b in pg.get_text('dict')['blocks'] if 150<b['bbox'][1]<440])
