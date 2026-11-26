import pymupdf, numpy as np
pix=pymupdf.Pixmap(sys.argv[1])
a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)[:,:,:3].astype(int)
H,W,_=a.shape
# print colour of a few spots
for (y,x) in [(240,80),(150,80),(240,85),(5,300),(263,300)]: print((y,x),a[y,x])
red=(a[:,:,0]>150)&(a[:,:,1]<120)&(a[:,:,2]<120)
cols=np.where(red[200:262].sum(0)>20)[0]
print('red cols',cols)
# gridlines: look at a gap column between bars
for x in [100,140]:
    col=a[:,x].sum(1)
    print('col',x,[ (y,int(col[y]/3)) for y in range(H) if col[y]<3*245])
