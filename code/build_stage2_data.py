"""Etapa 2 - assemble harmonised data files from the stage outputs.

Inputs (read-only):
  data/digitization/vintages_2023_2029.csv, data/digitization/vintages_2030_2036.csv
  data/realised_candidates.csv, data/realised_validation.md (human-readable)
  inputs/Zenodo/data_audit_table.csv (v2, 2 Oct 2026)
Outputs:
  data/pde_vintages.csv            long format, one row per edition x target year
  data/realised_series_2014_2025.csv
  data/data_audit_table.csv        v2 audit table + update column + all new entries

Conversion: GWmed x 8.76 = TWh (8,760 h; leap years not adjusted, documented).
Value policy: value_gwmed is the value extracted from the chart geometry for every
year (vector path or raster measurement). Where EPE printed a data label, the
(rounded) label is kept in printed_label_gwmed and used only as a check.
"""
import csv
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]          # workspace/
DATA = ROOT / "data"
H = 8.76
ACCESSED = "2026-11-26"
EPE = "https://www.epe.gov.br/sites-pt/publicacoes-dados-abertos/publicacoes/PublicacoesArquivos/"


def epe(path):
    return EPE + quote(path)


EDITIONS = {
    # edition: (role, status, publication_year, pub_year_note, url)
    "PDE 2023": ("evaluated", "final report published", 2014, "", epe("publicacao-47/topico-85/Relatório Final do PDE 2023.pdf")),
    "PDE 2024": ("evaluated", "final report published", 2015, "", epe("publicacao-45/topico-79/Relatório Final do PDE 2024.pdf")),
    "PDE 2026": ("evaluated", "final report published", 2017, "", epe("publicacao-40/topico-74/Cap8_Texto.pdf")),
    "PDE 2027": ("evaluated", "final report published", 2018, "inferred (data to Oct 2018)", epe("publicacao-332/topico-431/08 Oferta de Biocombustível_Texto.pdf")),
    "PDE 2029": ("evaluated", "final report published", 2019, "inferred (data to Jul 2019)", epe("publicacao-423/topico-487/08 Oferta de Biocombustíveis.pdf")),
    "PDE 2030": ("evaluated", "final report published (post-consultation)", 2021, "", epe("publicacao-490/PDE 2030_RevisaoPosCP_rv2.pdf")),
    "PDE 2031": ("evaluated", "final report published (post-consultation)", 2022, "", epe("publicacao-607/topico-637/PDE 2031_RevisaoPosCP_rvFinal_v2.pdf")),
    "PDE 2032": ("evaluated", "published; consolidated report not located, caderno used", 2022, "caderno dated 27 Dec 2022", epe("publicacao-689/topico-640/PDE 2032 - Oferta de Biocombustiveis_27dez2022_envio.pdf")),
    "PDE 2034": ("evaluated", "approved (file PDE2034_Aprovado); portaria number not verified", 2024, "", epe("publicacao-804/topico-758/PDE2034_Aprovado.pdf")),
    "PDE 2035": ("current", "approved, Portaria MME 923/2026 (30 Jun / 1 Jul 2026)", 2026, "approved 2026; studies concluded Dec 2025", "https://www.epe.gov.br/sites-pt/publicacoes-dados-abertos/publicacoes/Documents/PDE%202035_Relat%c3%b3rio%20Final_Envio%20MME_2026-11-05_rev4.pdf"),
    "PDE 2035 NT009 low": ("sensitivity_2035", "EPE technical note NT EPE/DPG/SDB/009/2025 (Sep 2025), not the approved plan", 2025, "", epe("publicacao-255/topico-797/NT-EPE-DPG-SDB-2025-09_Cenarios_de_oferta_de_etanol_2035.pdf")),
    "PDE 2035 NT009 medium": ("sensitivity_2035", "EPE technical note NT EPE/DPG/SDB/009/2025 (Sep 2025), not the approved plan", 2025, "", epe("publicacao-255/topico-797/NT-EPE-DPG-SDB-2025-09_Cenarios_de_oferta_de_etanol_2035.pdf")),
    "PDE 2035 NT009 high": ("sensitivity_2035", "EPE technical note NT EPE/DPG/SDB/009/2025 (Sep 2025), not the approved plan", 2025, "", epe("publicacao-255/topico-797/NT-EPE-DPG-SDB-2025-09_Cenarios_de_oferta_de_etanol_2035.pdf")),
    "PDE 2036": ("in_consultation", "public consultation, Portaria SNTEP/MME 3.246 of 7 Oct 2026 (DOU 8 Oct 2026, 30 days); no approval found", 2026, "", epe("publicacao-982/topico-851/PDE 2036_Caderno de Biocombustíveis e Combustíveis Sintéticos_v1_2026-10-28.pdf")),
}

NAME_FIX = {"PDE2035_NT009_baixo": "PDE 2035 NT009 low", "PDE2035_NT009_medio": "PDE 2035 NT009 medium",
            "PDE2035_NT009_alto": "PDE 2035 NT009 high"}


def norm_edition(e):
    if e in NAME_FIX:
        return NAME_FIX[e]
    m = re.fullmatch(r"PDE ?(\d{4})", e)
    return f"PDE {m.group(1)}" if m else e


def build_vintages():
    rows = []
    for f in sorted((DATA / "digitization").glob("vintages_20*.csv")):
        rows += list(csv.DictReader(open(f, encoding="utf-8")))
    out = []
    first_year = {}
    for r in rows:
        ed = norm_edition(r["edition"])
        ty = int(r["target_year"])
        first_year[ed] = min(first_year.get(ed, 9999), ty)
    for r in rows:
        ed = norm_edition(r["edition"])
        role, status, pub, pub_note, url = EDITIONS[ed]
        label = ""
        if r["type"] == "chart_label":
            m = re.search(r"extracted\s+(?:TWh\s+)?([0-9]+\.[0-9]+)", r["notes"])
            assert m, (ed, r["target_year"], r["notes"])
            val = float(m.group(1))
            label = r["value_gwmed"]
            # vector charts were read with pymupdf get_drawings(); everything else is a raster image
            vtype = "chart_vector" if "get_drawings" in r["method"] else "chart_raster_digitized"
        else:
            val = float(r["value_gwmed"])
            vtype = r["type"]
        ty = int(r["target_year"])
        out.append({
            "edition": ed, "role": role, "edition_status": status,
            "publication_year": pub, "publication_year_note": pub_note,
            "first_chart_year": first_year[ed], "target_year": ty,
            "value_gwmed": f"{val:.3f}", "value_twh": f"{val * H:.3f}",
            "unit_original": "GWmed (average GW over the year)",
            "type": vtype, "printed_label_gwmed": label,
            "uncertainty_gwmed": r["uncertainty_gwmed"] if not label else ("0.05" if vtype == "chart_raster_digitized" and ed == "PDE 2023" else ("0.02" if vtype == "chart_raster_digitized" else "0.01")),
            "series": "curva baseada no historico (historical-trend export curve to the SIN)",
            "source_file": r["source_file"], "pdf_page": r["pdf_page"], "printed_page": r["printed_page"],
            "figure": r["figure"], "url": url, "accessed": ACCESSED,
            "method": r["method"], "notes": r["notes"],
        })
    out.sort(key=lambda d: (list(EDITIONS).index(d["edition"]), d["target_year"]))
    apply_workbooks(out)
    with open(DATA / "pde_vintages.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return out


# EPE data workbooks published with the chapter (found in Etapa 7, cycle 1; downloaded 2026-11-26).
# Only PDE 2026 and PDE 2027 offer a chapter-8 workbook. Where available, the workbook value is the
# official number and replaces the chart extraction; the extraction is kept as a validation check.
WORKBOOKS = {
    "PDE 2026": ("wb_pde2026/Cap8_Dados.xlsx", "Gráfico 83",
                 epe("publicacao-40/topico-74/Cap8_Dados.xlsx")),
    "PDE 2027": ("wb_pde2027/08_Oferta_Biocombustiveis.xlsx", "Gráfico 8-7",
                 epe("publicacao-332/topico-431/08 Oferta Biocombustíveis.xlsx")),
}


def read_workbook(path, sheet):
    import openpyxl
    ws = openpyxl.load_workbook(DATA / path, data_only=True, read_only=True)[sheet]
    hdr, vals = None, {}
    for row in ws.iter_rows(values_only=True):
        cells = [str(c) if c is not None else "" for c in row]
        if "Ano" in cells:
            hdr = cells
            continue
        if hdr and row[hdr.index("Ano")] is not None:
            try:
                vals[int(row[hdr.index("Ano")])] = float(row[hdr.index("Curva baseada no histórico")])
            except (TypeError, ValueError):
                pass
    return vals


def apply_workbooks(out):
    check = []
    for ed, (path, sheet, url) in WORKBOOKS.items():
        wb = read_workbook(path, sheet)
        for r in out:
            if r["edition"] != ed:
                continue
            y = r["target_year"]
            extracted = float(r["value_gwmed"])
            off = wb[y]
            check.append({"edition": ed, "target_year": y, "workbook_gwmed": f"{off:.4f}",
                          "chart_extraction_gwmed": f"{extracted:.3f}", "diff_gwmed": f"{extracted - off:+.4f}",
                          "chart_method": "vector (pymupdf get_drawings)" if r["type"] == "chart_vector" else r["type"]})
            r.update(value_gwmed=f"{off:.3f}", value_twh=f"{off * H:.3f}", type="official_workbook",
                     uncertainty_gwmed="0", source_file=f"data/{path}", figure=f"{sheet} (workbook) = {r['figure']}",
                     url=url, method="EPE data workbook published with the chapter (sheet " + sheet + ")",
                     notes=f"chart extraction {extracted:.3f} (diff {extracted - off:+.4f}); " + r["notes"])
    with open(DATA / "digitization" / "workbook_validation.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(check[0]))
        w.writeheader()
        w.writerows(check)
    mx = max(abs(float(c["diff_gwmed"])) for c in check)
    print(f"workbook validation: {len(check)} values, max |chart - workbook| = {mx:.4f} GWmed")
    write_cane_projections()


CANE_SHEETS = {"PDE 2026": ("wb_pde2026/Cap8_Dados.xlsx", "Gráfico 78"),
               "PDE 2027": ("wb_pde2027/08_Oferta_Biocombustiveis.xlsx", "Gráfico 8-2")}


def write_cane_projections():
    """Projected total cane (million tonnes, 'Cana Total') from the two EPE workbooks."""
    import openpyxl
    rows = []
    for ed, (path, sheet) in CANE_SHEETS.items():
        ws = openpyxl.load_workbook(DATA / path, data_only=True, read_only=True)[sheet]
        hdr = None
        for row in ws.iter_rows(values_only=True):
            cells = [str(c) if c is not None else "" for c in row]
            if "Ano" in cells:
                hdr = cells
                continue
            if hdr and isinstance(row[hdr.index("Ano")], (int, float)):
                rows.append({"edition": ed, "year": int(row[hdr.index("Ano")]),
                             "cane_mt": f"{float(row[hdr.index('Cana Total')]):.2f}",
                             "source": f"data/{path} sheet {sheet} ('Cana Total', million tonnes)"})
    with open(DATA / "pde_cane_projections.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"pde_cane_projections.csv: {len(rows)} rows")


REALISED = [
    # year, GWh, status, primary source, second source / check
    (2014, 19081, "CONFLICT", "UNICA long table (MME data: production minus self-consumption), Feb 2021 p.6 / Feb 2022 p.5 / 2024 annex", "EPE Conjuntura 2014: 2.1 GWmed = 18,396 GWh (-3.6%, outside rounding interval)"),
    (2015, 20431, "CONFLICT", "UNICA long table (MME data), Feb 2021 / Feb 2022; 2024 annex revises to 20,292", "EPE Conjuntura 2015: 2.5 GWmed = 21,900 GWh (+7.2%, outside rounding interval)"),
    (2016, 21204, "CONFIRMED (two UNICA data sets, MME and CCEE, 0.15% apart; not fully independent)", "UNICA long table (MME data), all vintages", "UNICA Sep 2018 (CCEE): 21,236 GWh; EPE Conjuntura 2016 (2.8 GWmed) contradicts EPE 2017 edition (implies ~2.38 GWmed)"),
    (2017, 21305, "CONFIRMED", "UNICA long table (MME data), all vintages", "EPE Conjuntura 2017: 2.4 GWmed = 21,024 GWh (inside rounding); UNICA Sep 2018 (CCEE) 21,444"),
    (2018, 21583, "CONFIRMED", "UNICA long table (MME data), all vintages", "EPE Conjuntura 2018: 2.5 GWmed = 21,900 GWh (inside rounding); UNICA Jul 2019 CCEE monthly sum ~21,581"),
    (2019, 22407, "CONFIRMED", "UNICA Feb 2021 / Feb 2022 bulletins (CCEE)", "EPE Conjuntura 2019: 2.6 GWmed = 22,776 GWh (inside rounding); UNICA MME vintages 22,509 / 22,564"),
    (2020, 22604, "CONFIRMED (two sources)", "UNICA Feb 2021 bulletin p.5: 22,604,406 MWh (CCEE); restated Feb 2022 p.3 and p.5", "EPE NT EPE/DPG/SDB/2021/03 p.33/26: 'injetaram no SIN 2,6 GWmed' = 22,776 GWh (x8.76) / 22,838 (x8.784); 22,604 GWh = 2.573 GWmed, rounds to 2.6"),
    (2021, 20202, "CONFIRMED", "UNICA Feb 2022 bulletin (CCEE)", "EPE NT EPE/DPG/SDB/2022/02: 2.3 GWmed = 20,148 GWh (inside rounding)"),
    (2022, 18397, "CONFIRMED", "UNICA Mar/Apr/May 2024 bulletins (CCEE)", "EPE Conjuntura 2022: 2.1 GWmed = 18,396 GWh; UNICA MME 2024 annex 18,945 (+3.0%, different concept)"),
    (2023, 20973, "CONFIRMED", "UNICA Mar 2024 bulletin and news page (CCEE)", "EPE Conjuntura 2023: 2.4 GWmed = 21,024 GWh (inside rounding)"),
    (2024, 21218, "CONFIRMED", "UNICA Mar 2025 bulletin; Jun 2026 bulletin (CCEE)", "EPE Conjuntura 2024: 2.4 GWmed = 21,024 GWh (inside rounding)"),
    (2025, 20409, "CONFIRMED", "UNICA Jun 2026 bulletin 'Geracao para a rede e capacidade instalada' (CCEE)", "EPE Conjuntura 2025: 2.3 GWmed = 20,148 GWh (inside rounding); EPE -4% vs 2024, UNICA -3.8%"),
]


def build_realised():
    out = []
    for y, gwh, st, src, chk in REALISED:
        hours = 8784 if y % 4 == 0 else 8760
        out.append({"year": y, "realised_gwh": gwh, "realised_twh": f"{gwh / 1000:.3f}",
                    "realised_gwmed_8760h": f"{gwh / 8760:.3f}", "realised_gwmed_calendar_hours": f"{gwh / hours:.3f}",
                    "underlying_data": "MME (production minus self-consumption)" if y <= 2018 else "CCEE metering (generation to the SIN)",
                    "verification_status": st, "primary_source": src, "second_source_or_check": chk,
                    "detail": "see data/realised_candidates.csv and data/realised_validation.md"})
    with open(DATA / "realised_series_2014_2025.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    return out


UPDATES_V2 = {
    ("Realised bioelectricity to grid", "2017"): "2026-11-26: CONFIRMED by EPE Conjuntura 2017 (2.4 GWmed, inside rounding). Note: UNICA long-table value rests on MME data; CCEE-based UNICA Sep 2018 gives 21,444 (+0.65%).",
    ("Realised bioelectricity to grid", "2018"): "2026-11-26: CONFIRMED by EPE Conjuntura 2018 (2.5 GWmed, inside rounding). MME-based; CCEE monthly sum ~21,581.",
    ("Realised bioelectricity to grid", "2020"): "2026-11-26: NOW CONFIRMED (two sources): UNICA Feb 2021 bulletin p.5, 22,604,406 MWh (CCEE), https://unicadata.com.br/arquivos/pdfs/2021/02/f96da1301612bdaf6a8f171b06524932.pdf ; EPE NT EPE/DPG/SDB/2021/03 p.33/26, 2.6 GWmed (rounded; 22,604 GWh = 2.573 GWmed).",
    ("PDE 2027 projection anchor", "2017"): "2026-11-26: CONFIRMED by vector extraction of Grafico 8-7 (bar = 2.435 GWmed = 21.331 TWh; printed label 2.4).",
    ("PDE 2027 projection anchor", "2022"): "2026-11-26: CONFIRMED by vector extraction of Grafico 8-7 (bar = 3.215 GWmed = 28.163 TWh). Previous 'not independently confirmed' status superseded.",
    ("PDE 2027 projection anchor", "2027"): "2026-11-26: CONFIRMED by vector extraction of Grafico 8-7 (bar = 4.145 GWmed = 36.310 TWh; printed label 4.1 = 35.92 TWh). The legacy anchor equals the bar height, not the rounded label.",
    ("PDE 2035 bioelectricity projection (historical-trend curve)", "2035"): "2026-11-26: SUPERSEDED as headline value. Approved PDE 2035 Relatorio Final (Fig. 8-13, p.304) gives ~3.4 GWmed (extracted 3.442) for 2035; the NT009 values (3.8-4.2) are a different, higher series (2026: 2.88 vs 2.47) and are kept only as a sensitivity (decision of 26 Nov 2026).",
    ("PDE successor plan status", "Sept 2026"): "2026-11-26: PDE 2035 remains current. PDE 2036 Relatorio Sintese is in public consultation (Portaria SNTEP/MME 3.246, 7 Oct 2026); no approval found.",
}


def build_audit(vint, real):
    # v2 audit table: legacy_v2/ in the public repository, inputs/Zenodo/ in the working folder
    leg = ROOT / "legacy_v2" if (ROOT / "legacy_v2").exists() else ROOT / "inputs" / "Zenodo"
    src = leg / "data_audit_table.csv"
    old = list(csv.DictReader(open(src, encoding="utf-8")))
    fields = list(old[0].keys()) + ["update_2026_11_26"]
    rows = []
    for r in old:
        r = dict(r)
        r.pop(None, None)
        r["update_2026_11_26"] = UPDATES_V2.get((r["series"], r["year"]), "")
        rows.append(r)
    for y, gwh, st, srcd, chk in REALISED:
        if y >= 2017:
            continue
        rows.append({"series": "Realised bioelectricity to grid", "year": y, "value": gwh, "unit": "GWh",
                     "coverage": "sugarcane bagasse+straw to SIN", "publication": srcd, "pub_date_or_version": "see realised_candidates.csv",
                     "page_or_table": "see realised_candidates.csv", "url": "https://unicadata.com.br/arquivos/pdfs/2022/02/09ac2744aba07610bd1041fb78592365.pdf",
                     "verification_status": f"{st} -- check: {chk}", "update_2026_11_26": "new entry (Etapa 2)"})
    rows.append({"series": "Realised bioelectricity to grid (benchmark only)", "year": 2013, "value": 15983, "unit": "GWh",
                 "coverage": "sugarcane bagasse+straw to SIN ('Oferta a rede')",
                 "publication": "UNICA, Bioeletricidade em Numeros - Fevereiro/2022, table 'Geracao de bioeletricidade sucroenergetica, 2012 a 2021 (GWh)'",
                 "pub_date_or_version": "2022-02", "page_or_table": "p.5 (data/realised_sources/unica_2022_02.txt)",
                 "url": "https://unicadata.com.br/arquivos/pdfs/2022/02/09ac2744aba07610bd1041fb78592365.pdf",
                 "verification_status": "Same table and series as the 2014-2016 values; used only as R(pub-1) for the no-change benchmark of PDE 2023",
                 "update_2026_11_26": "new entry (Etapa 7, cycle 2)"})
    for c in csv.DictReader(open(DATA / "pde_cane_projections.csv", encoding="utf-8")):
        rows.append({"series": f"{c['edition']} projected sugarcane processing (Cana Total)", "year": c["year"],
                     "value": c["cane_mt"], "unit": "million tonnes", "coverage": "national, plan projection",
                     "publication": f"EPE {c['edition']} chapter-8 data workbook", "pub_date_or_version": EDITIONS[c['edition']][2],
                     "page_or_table": c["source"], "url": WORKBOOKS[c["edition"]][2],
                     "verification_status": "Official workbook value", "update_2026_11_26": "new entry (Etapa 7, cycle 2)"})
    for v in vint:
        lab = f"; printed label {v['printed_label_gwmed']}" if v["printed_label_gwmed"] else ""
        rows.append({"series": f"{v['edition']} historical-trend curve ({v['role']})", "year": v["target_year"],
                     "value": v["value_gwmed"], "unit": f"GWmed ({v['value_twh']} TWh at 8.76)",
                     "coverage": "sugarcane bioelectricity exported to SIN, EPE 'curva baseada no historico'",
                     "publication": f"EPE {v['edition']} -- {v['edition_status']}", "pub_date_or_version": v["publication_year"],
                     "page_or_table": f"{v['figure']}, PDF p.{v['pdf_page']} / printed p.{v['printed_page']}", "url": v["url"],
                     "verification_status": f"{v['type'].upper()} +/-{v['uncertainty_gwmed']} GWmed{lab}; overlay check image data/digitization/check_*.png",
                     "update_2026_11_26": "new entry (Etapa 2)"})
    with open(DATA / "data_audit_table.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    v = build_vintages()
    r = build_realised()
    a = build_audit(v, r)
    print(f"pde_vintages.csv: {len(v)} rows; realised: {len(r)} rows; audit table: {len(a)} rows")
