"""Render check PNGs with measured points overlaid (in-memory only; source PDFs are never saved).
usage: python -I make_checks_2329.py <scratch_dir_with_json> <out_dir>"""
import sys, json, re
import pymupdf
S,O=sys.argv[1],sys.argv[2]
B='data/pde_sources/'
jobs={'2024':'pde2024_relatorio_final_pdf_367','2026':'pde2026_cap8_texto_pdf_14','2027':'pde2027_cap08_texto_pdf_13','2029':'pde2029_cap08_pdf_13'}
for ed,n in jobs.items():
    o=json.load(open(f'{S}/_vec_{n}.json',encoding='utf-8'))
    doc=pymupdf.open(B+o['file']); pg=doc[o['page']-1]
    xs=[b['x0'] for b in o['bars']]+[b['x1'] for b in o['bars']]
    top=min(b['top_y'] for b in o['bars'])
    clip=pymupdf.Rect(min(xs)-60,min(c['grid_y'] for c in o['calibration'])-25,max(xs)+40,o['baseline_y']+45)
    for c in o['calibration']:
        pg.draw_line((min(xs)-8,c['grid_y']),(min(xs)-2,c['grid_y']),color=(0,0.7,0),width=0.6)
    for b in o['bars']:
        xc=(b['x0']+b['x1'])/2
        pg.draw_line((b['x0']-2,b['top_y']),(b['x1']+2,b['top_y']),color=(0,0,1),width=0.5)
        pg.draw_circle((xc,b['top_y']),1.2,color=(0,0,1),fill=(1,1,0),width=0.4)
        pg.insert_text((b['x0']-1,b['top_y']+9),f"{b['value']:.3f}",fontsize=5.5,color=(0,0,1))
    pg.insert_text((clip.x0+3,clip.y1-3),f"PDE {ed} vector: blue line = measured bar top, yellow dot centre; green ticks = calibration gridlines",fontsize=5,color=(0,0,1))
    pg.get_pixmap(dpi=300,clip=clip).save(f'{O}/check_pde{ed}.png')
# 2023 raster
o=json.load(open(f'{S}/raster2023.json'))
k=3
src=pymupdf.open(); img=pymupdf.Pixmap(f'{S}/pde2023_img.png')
pg=src.new_page(width=img.width*k,height=img.height*k)
pg.insert_image(pg.rect,filename=f'{S}/pde2023_img.png')
for gy,t in zip(o['grid_px'],o['ticks']):
    pg.draw_line((40*k,gy*k),(62*k,gy*k),color=(0,0.7,0),width=1)
for b in o['bars']:
    pg.draw_line(((b['x0']-3)*k,b['edge_px']*k),((b['x1']+3)*k,b['edge_px']*k),color=(0,0,1),width=1)
    pg.draw_circle((((b['x0']+b['x1'])/2)*k,b['edge_px']*k),2.5,color=(0,0,1),fill=(1,1,0),width=0.8)
    pg.insert_text(((b['x0']-2)*k,(b['edge_px']+12)*k),f"{b['value']:.2f}",fontsize=14,color=(0,0,1))
pg.insert_text((5,img.height*k-5),"PDE 2023 raster (native 588x328 JPEG, x3 nearest): blue = measured top of red bar; green = gridline centroids",fontsize=12,color=(0,0,1))
pg.get_pixmap(dpi=72).save(f'{O}/check_pde2023.png')
