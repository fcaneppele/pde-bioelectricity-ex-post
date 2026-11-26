import pymupdf
S='data/pde_sources/'
out=sys.argv[1]; f=sys.argv[2]; p=int(sys.argv[3]); minw=int(sys.argv[4])
d=pymupdf.open(S+f); pg=d[p-1]
for info in pg.get_image_info(xrefs=True):
    if info['width']>=minw:
        x=info['xref']; pix=pymupdf.Pixmap(d,x)
        print(x, info['bbox'], info['width'], info['height'], 'n',pix.n,'alpha',pix.alpha, 'cs',pix.colorspace, 'smask', d.xref_get_key(x,'SMask'), 'transform', info['transform'])
        if pix.alpha or (pix.colorspace and pix.colorspace.n!=3): pix=pymupdf.Pixmap(pymupdf.csRGB,pix)
        pix.save(out+f'_x{x}.png')
