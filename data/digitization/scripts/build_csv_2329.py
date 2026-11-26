"""Build vintages_2023_2029.csv from the extraction JSONs. usage: python -I build_csv_2329.py <scratch> <out_csv>"""
import sys, json, csv
S,OUT=sys.argv[1],sys.argv[2]
V='pymupdf get_drawings: top y of bar subpath of legend-swatch colour -> linear least-squares map from gridline y to tick label value (ticks 0-8)'
R='raster: native embedded JPEG 588x328 (pymupdf extract); per-column red-run top edge with sub-pixel colour-fraction, median over bar columns; linear fit of 10 grey gridline centroids (ticks 0-9)'
eds=[
 dict(ed='PDE 2023',pub='2014',js='raster2023.json',kind='r',src='pde_sources/pde2023/relatorio_final.pdf',pdf=291,impr='290',fig='Gráfico 139',labels={2014:1.9,2023:3.4},gr=None),
 dict(ed='PDE 2024',pub='2015',js='_vec_pde2024_relatorio_final_pdf_367.json',kind='v',src='pde_sources/pde2024/relatorio_final.pdf',pdf=367,impr='367',fig='Gráfico 133',labels={2015:2.3,2024:3.7},gr=None),
 dict(ed='PDE 2026',pub='2017',js='_vec_pde2026_cap8_texto_pdf_14.json',kind='v',src='pde_sources/pde2026/cap8_texto.pdf',pdf=14,impr='208',fig='Gráfico 83 (inventory: "8-3")',labels={2016:2.8,2026:4.1},gr='_vec_pde2026_cap8_graficos_pdf_7.json'),
 dict(ed='PDE 2027',pub='2018 (inferred)',js='_vec_pde2027_cap08_texto_pdf_13.json',kind='v',src='pde_sources/pde2027/cap08_texto.pdf',pdf=13,impr='196',fig='Gráfico 8-7',labels={2017:2.4,2027:4.1},gr='_vec_pde2027_cap08_graficos_pdf_7.json'),
 dict(ed='PDE 2029',pub='2019 (inferred)',js='_vec_pde2029_cap08_pdf_13.json',kind='v',src='pde_sources/pde2029/cap08.pdf',pdf=13,impr='210',fig='Gráfico 8-7',labels={2020:2.7,2029:4.4},gr='_vec_pde2029_cap08_graficos_pdf_7.json'),
]
rows=[]
for e in eds:
    o=json.load(open(f"{S}/{e['js']}",encoding='utf-8'))
    g={b['year']:b['value'] for b in json.load(open(f"{S}/{e['gr']}",encoding='utf-8'))['bars']} if e['gr'] else {}
    for b in o['bars']:
        y=b['year']; x=b['value']
        dig=round(x,2) if e['kind']=='r' else round(x,3)
        unc=0.05 if e['kind']=='r' else 0.01
        meth=R if e['kind']=='r' else V
        notes=[]
        if g: notes.append(f"_Gráficos file p7 cross-check {g[y]:.3f} (diff {g[y]-x:+.3f})")
        if y in e['labels']:
            lab=e['labels'][y]
            notes.insert(0,f"printed data label {lab}; extracted {dig} (residual extracted-label {x-lab:+.3f}); extracted TWh {x*8.76:.3f}")
            val,typ=lab,'chart_label'
        else:
            val,typ=dig,('chart_raster_digitized' if e['kind']=='r' else 'chart_vector')
        if e['kind']=='r': notes.append(f"edge IQR across columns {b['edge_px_iqr']:.2f} px; {abs(o['slope']):.4f} GWmed/px")
        rows.append([e['ed'],e['pub'],y,val,f"{val*8.76:.3f}",typ,e['src'],e['pdf'],e['impr'],e['fig'],meth,unc,'; '.join(notes)])
with open(OUT,'w',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh); w.writerow('edition,publication_year,target_year,value_gwmed,value_twh,type,source_file,pdf_page,printed_page,figure,method,uncertainty_gwmed,notes'.split(','))
    w.writerows(rows)
print(len(rows))
