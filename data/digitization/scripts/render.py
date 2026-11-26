import pymupdf
S='data/pde_sources/'
out=sys.argv[1]; f=sys.argv[2]; p=int(sys.argv[3]); dpi=int(sys.argv[4])
clip=None
if len(sys.argv)>5: clip=pymupdf.Rect(*map(float,sys.argv[5].split(',')))
pg=pymupdf.open(S+f)[p-1]
pg.get_pixmap(dpi=dpi,clip=clip).save(out)
