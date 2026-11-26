# Realised sugarcane bioelectricity supplied to the grid (SIN), 2014–2025: validation

Accessed 2026-11-26. Every value below was read from the opened document (PDF text layer plus a rendered page image for the tables and charts). Full citations (URL, PDF and printed page, table, exact quote) are in `realised_candidates.csv` (66 rows). Downloads are in `realised_sources/` and scripts in `realised_sources_scripts/`.

## Sources and what they measure

| Code | Source | Concept | Notes |
|---|---|---|---|
| **U-CCEE** | UNICA "Bioeletricidade em Números" bulletins (Feb 2021, Feb 2022, Mar/Apr/May 2024, Mar 2025, Jun 2026) plus UNICA news pages | Cane bagasse+straw generation **to the grid (SIN), from CCEE** metering, excluding self-consumption | Headline series in the manuscript. UNICA's own long tables use CCEE **only from 2019 on**. |
| **U-MME** | UNICA long-run tables: Feb 2021 p.6 and Feb 2022 p.5 (2012–2018 rows), and the May/Jul 2024 bulletin annex (1970–2022) | MME data: **total cane-mill production minus self-consumption** | A different concept and a different vintage. The 2024 annex revised 2015, 2019, 2020, 2021 and 2022. |
| **U-2018/19** | UNICA bulletin Sep 2018 (CCEE, "centro de gravidade") and UNICA Jul 2019 (chart labels in TWh, 1 decimal) | Mixed | Older vintages. |
| **EPE** | EPE "Análise de Conjuntura dos Biocombustíveis", one edition per year 2014–2025 | "As usinas sucroenergéticas injetaram no SIN X GWméd", **source CCEE**. Covers cane mills only: other biomasses are reported separately in section 5.2. | Rounded to 0.1 GWmed, which is about ±438 GWh (±2%). It is therefore a coarse check. It is not fully independent of U-CCEE because both rest on CCEE data, but the compiler is different. |
| CCEE | dadosabertos.ccee.org.br (CKAN API) and www.ccee.org.br | — | **Blocked**: HTTP 403 "Acesso bloqueado" on both hosts with plain curl. I did not try to work around it. |
| BEN | — | Total generation including self-consumption, a different concept | Not needed and not used. |

Conversion: GWmed × 8.76 = TWh. For leap years 2016, 2020 and 2024 the ×8.784 value is shown in brackets.

## Year-by-year results

| Year | U-CCEE (GWh) | U-MME (GWh), by vintage | Other UNICA | EPE GWmed → GWh ×8.76 [×8.784] | Recommended value vs EPE | Recommended (GWh) | Status |
|---|---|---|---|---|---|---|---|
| 2014 | — | 19,081 (2021, 2022, 2024) | 19.3 TWh (Sep 2018, Jul 2019) | 2.1 → 18,396 (interval 17,958–18,834) | +3.7%, outside the rounding interval | 19,081 | **CONFLICT** (UNICA-MME vs EPE/CCEE) |
| 2015 | — | 20,431 (2021, 2022); **20,292 (2024 rev.)** | 20.4 TWh (Sep 2018); 20.2 TWh (Jul 2019) | 2.5 → 21,900 | −6.7%, outside | 20,431 (flag: 20,292 in latest MME vintage) | **CONFLICT** |
| 2016 | 21,236 (Sep 2018, CCEE) | 21,204 (all vintages) | 21.2 TWh | 2.8 → 24,528 [24,595] in the 2016 edition; the 2017 edition implies ≈2.38 → ≈20,850 [20,890] | −13.6% vs the 2016 edition; about +1.5% vs the 2017-implied value | 21,204 | **CONFIRMED** (U-MME vs U-CCEE differ by 0.15%; EPE 2016 edition conflicts and contradicts EPE's own 2017 edition) |
| 2017 | 21,444 (Sep 2018, CCEE; monthly chart sums to 21,444) | 21,305 (all vintages) | 21.4 TWh | 2.4 → 21,024 (20,586–21,462) | +1.3%, inside | 21,305 | **CONFIRMED** (EPE inside the rounding interval; U-CCEE +0.65%) |
| 2018 | ≈21,581 (Jul 2019 monthly chart sum); "21,5 mil GWh" | 21,583 (all vintages) | 21.5 TWh | 2.5 → 21,900 (21,462–22,338) | −1.4%, inside | 21,583 | **CONFIRMED** |
| 2019 | 22,407 (Feb 2021: 22,407,293 MWh; Feb 2022) | **22,509** (Feb 2021 p.6); **22,564** (2024 annex) | — | 2.6 → 22,776 (22,338–23,214) | −1.6%, inside | 22,407 | **CONFIRMED** (flag: the MME vintages are 0.5–0.7% higher) |
| **2020** | **22,604** (Feb 2021 p.5: **22,604,406 MWh**, CCEE; Feb 2022 p.3 and p.5) | **22,778** (2024 annex, MME) | — | 2.6 → 22,776 [**22,838**]; interval [22,399–23,278] | **−1.0%** (×8.784), inside. 22,604 GWh = 2.573 GWmed, which rounds to 2.6 | **22,604** | **CONFIRMED** (two sources) |
| 2021 | 20,202 (Feb 2022, CCEE); Mar 2023 news ("−8.9%" to 18.4) implies ≈20,194 | 20,231 (2024 annex) | — | 2.3 → 20,148 (19,710–20,586) | +0.3%, inside | 20,202 | **CONFIRMED** |
| 2022 | 18,397 (Mar/Apr/May 2024 bulletins); "18,4 mil GWh" (Mar 2023 news) | **18,945** (2024 annex, +3.0%) | — | 2.1 → 18,396 (17,958–18,834) | 0.0% | 18,397 | **CONFIRMED** (flag: the MME vintage is 3% higher) |
| 2023 | 20,973 (Mar 2024 bulletin; Mar 2024 news; Mar 2025 bulletin; 2024 annex) | — | — | 2.4 → 21,024 | −0.2%, inside | 20,973 | **CONFIRMED** |
| 2024 | 21,218 (Mar 2025 bulletin; UNICA web page; Jun 2026 bulletin) | — | — | 2.4 → 21,024 [21,082] | +0.6% [×8.784], inside | 21,218 | **CONFIRMED** |
| 2025 | 20,409 (Jun 2026 bulletin) | — | — | 2.3 → 20,148 (19,710–20,586) | +1.3%, inside | 20,409 | **CONFIRMED** (EPE also gives −4% vs 2024; UNICA gives −3.8%) |

## Priority: 2020

- **UNICA, Bioeletricidade em Números, Feb 2021**, PDF p.5 (no printed number). Table "Geração de bioeletricidade para a rede, por tipo de biomassa, 2019 e 2020 (MWh)", column Bagaço de cana: **22.604.406 MWh**. Prepared by UNICA (2021) from CCEE (2021). Running text: "a biomassa da cana representou 22.604 GWh ou 82%". URL: https://unicadata.com.br/arquivos/pdfs/2021/02/f96da1301612bdaf6a8f171b06524932.pdf
- **UNICA, Bioeletricidade em Números, Feb 2022**, PDF p.3 / printed 3. Table "Geração de bioeletricidade para a rede, por tipo de biomassa, 2019 a 2021 (GWh)": 2020 bagaço = **22.604**. The same value appears on p.5 / printed 5 in the 2012–2021 series, where the note says 2019–2021 come from CCEE. URL: https://unicadata.com.br/arquivos/pdfs/2022/02/09ac2744aba07610bd1041fb78592365.pdf
- **EPE, NT EPE/DPG/SDB/2021/03 (Ano 2020)**, PDF p.33 / printed 26: "As usinas sucroenergéticas injetaram no SIN **2,6 GWméd**, 0,8% superior ao verificado em 2019" (CCEE, 2021b). This converts to 22.78 TWh (×8.76) or 22.84 TWh (×8.784). The UNICA value is 2.573 GWmed, which sits inside the rounding interval. The year-on-year change also agrees: UNICA-CCEE gives +0.9% and EPE gives +0.8%.
- **Revision flag:** UNICA's May/Jul 2024 bulletin annex (PDF p.7, printed 6) gives **22,778 GWh** for 2020. That figure is MME data computed as production minus self-consumption, not CCEE. It is a different concept, not a correction of the CCEE figure. Diff +0.77%.
- **Minor inconsistency:** EPE's 2021 edition says 2021 was "12% inferior" to 2020. UNICA-CCEE implies −10.6% (or −10.4% in GWmed). The 2.3 and 2.6 GWmed values themselves are consistent with UNICA.
- **Verdict:** 22,604 GWh is **CONFIRMED** by two documents (UNICA-CCEE, with EPE-CCEE agreeing at ±2% resolution). The audit status "USER-SUPPLIED, not verified" can be upgraded, using the stable URLs above.

## Revisions and vintage problems

1. **Methodological break in UNICA's long series.** The Feb 2021 and Feb 2022 tables take 2012–2018 (2011–2018 in 2021) from **MME** and 2019 onward from **CCEE**. Footnote 4 of the Feb 2021 bulletin says: "Pode haver pequena diferença entre os valores consolidados pela CCEE e pelo MME". The manuscript's 2017–2018 values (21,305 and 21,583) are therefore MME-based, while 2019–2025 are CCEE-based. CCEE-based alternatives exist for 2016 (21,236) and 2017 (21,444), from the Sep 2018 bulletin p.4, and for 2018 (≈21,581, the sum of the Jul 2019 monthly chart). The differences are small (+0.15%, +0.65%, ~0%).
2. **2019 has three UNICA values:** 22,407 (CCEE, Feb 2021 p.5 and Feb 2022), 22,509 (MME, Feb 2021 p.6, the same bulletin) and 22,564 (MME 2024 vintage). The manuscript uses 22,407 (CCEE), which is consistent with 2020–2025.
3. **The 2024 UNICA annex (MME 2024 vintage) revises** 2015 (20,431 → 20,292), 2019 (→22,564), 2020 (→22,778), 2021 (→20,231) and 2022 (→18,945, +3%). These are MME production-minus-self-consumption figures, not CCEE grid metering. For a CCEE-consistent series, keep the bulletin values.
4. **Older UNICA vintages:** 2014 was 19.3 TWh and 2015 was 20.4 TWh (Sep 2018) or 20.2 TWh (Jul 2019). Both were later 19,081 and 20,431.
5. **The CCEE-based values have not been revised** in later bulletins: 2023 = 20,973 in the 2024 and 2025 bulletins, and 2024 = 21,218 in the 2025 and 2026 bulletins. Internal checks: the Feb 2022 total for 2012–2021 (196,867), the Mar 2023 total for 2008–2022 (238,105) and the Feb 2021 total for 2011–2020 (186,436) all re-sum exactly from the tabulated values.
6. **EPE 2014–2016 are unreliable as a check.** EPE gives 2.1, 2.5 and 2.8 GWmed, with stated growth of +18.5% (2015) and +11.6% (2016). UNICA shows +7.1% and +3.8%. EPE's 2017 edition then says 2017 (2.4) was only +0.9% over 2016, which implies 2016 ≈ 2.38 GWmed and contradicts its own 2016 edition (2.8). EPE 2016 Tabela 6 (PDF p.56, printed 55) has a "Brasil" row of 24.9 / 27.1 / 28.6 labelled GWh (actually TWh, scope unclear). It matches neither series and is recorded as anomalous.

## Recommended series (GWh, sugarcane bagasse+straw to SIN)

2014 19,081 (CONFLICT) · 2015 20,431 (CONFLICT) · 2016 21,204 (CONFIRMED*) · 2017 21,305 · 2018 21,583 · 2019 22,407 · **2020 22,604** · 2021 20,202 · 2022 18,397 · 2023 20,973 · 2024 21,218 · 2025 20,409. All 2017–2025 values are CONFIRMED.

*In 2016 the two sources agree (MME 21,204 vs CCEE 21,236), but both are UNICA compilations. EPE's 2016 edition conflicts with them, while the value implied by EPE's 2017 edition agrees.

If 2014–2015 are used, add a footnote: EPE/CCEE gives 2.1 GWmed (≈18.4 TWh) for 2014 and 2.5 GWmed (≈21.9 TWh) for 2015, and the UNICA values for 2012–2018 come from MME, not CCEE.
