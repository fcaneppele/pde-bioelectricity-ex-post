# Inventário das edições do PDE (EPE/MME): onde está a projeção da bioeletricidade de cana exportada/injetada no SIN

Data de acesso a todas as fontes: 2026-11-26.

## Escopo e método

- **Objeto:** projeções da **eletricidade de biomassa de cana (bagaço/palha) exportada ou injetada no SIN**. Não entram geração total, potencial técnico nem capacidade instalada, exceto quando a edição só oferece isso; nesses casos a tabela informa.
- **Edições cobertas:** todas as edições cujo horizonte se sobrepõe a 2015–2025 e que existem no site da EPE: PDE 2019, 2020, 2021, 2022, 2023, 2024, 2026, 2027, 2029, 2030, 2031, 2032, 2034 e 2035. O **PDE 2036** foi incluído a pedido, embora seu horizonte (2027–2036) não se sobreponha a 2015–2025.
- **Como as edições foram identificadas:** pela listagem https://www.epe.gov.br/pt/publicacoes-dados-abertos/publicacoes/plano-decenal-de-expansao-de-energia-pde e por páginas `.../plano-decenal-de-expansao-de-energia-AAAA`.
- **Como os PDFs foram obtidos:** baixados com `curl` sem User-Agent falso para `data/pde_sources/pdeAAAA/`. O log das baixas está em `data/pde_sources/download_log.txt`. Nenhum host bloqueou as requisições.
- **Como o texto foi lido:** extraído com `pdftotext -enc UTF-8 -layout`. Os scripts ficaram fora da pasta de fontes.
- **Termos buscados:** "bioeletricidade", "bagaço", "exporta", "injet", "GWm", "MWm".
- **Verificação visual:** as páginas dos gráficos foram renderizadas com `pdftoppm` e conferidas visualmente para confirmar a que série pertence cada rótulo e se o eixo é anual.
- **Valores:** **não houve digitalização de gráficos.** Só são registrados valores impressos no texto ou rótulos de dados impressos no próprio gráfico, sempre indicados como "rótulo".
- **Páginas:** "pág. PDF" é a posição no arquivo PDF; "impr." é o número impresso na página.

Legenda das curvas usadas pela EPE desde o PDE 2023:
- **"Curva de conversão / curva baseada no histórico":** fator histórico de exportação (kWh/t de cana, energia exportada pelo setor ÷ cana processada) aplicado à cana projetada. É a curva conceitualmente **comparável** à geração para a rede realizada (UNICA/CCEE).
- **"Potencial técnico":** fator das usinas vencedoras de leilões aplicado a todo o bagaço. Pressupõe aproveitamento pleno, portanto **não comparável**.
- **"ACR":** energia contratada em leilões, incluindo PROINFA. **Não comparável:** é contrato, não geração.

## Tabela

| edição | ano de publicação | status | horizonte | onde está (doc., figura/tabela, pág. PDF / impr., URL) | unidade | anual ou âncoras | comparável? | observação |
|---|---|---|---|---|---|---|---|---|
| PDE 2019 | 2010 (ficha "MME/EPE, 2010") | final publicado; nº da portaria não verificado | 2010–2019 | Relatório Final, cap. Oferta de Biocombustíveis, Gráf. 114 e 115, PDF 253 / impr. 251 [U1] | MWméd | eixo anual 2010–19; rótulos só em 2010 e 2019 | **não** (só potencial técnico + ACR) | texto: pleno aproveitamento do bagaço daria ">10 GWmed" em 2019; oferta adicional ">9,1 GWmed" (PDF 252–253) |
| PDE 2020 | 2011 | final publicado; portaria n.v. | 2011–2020 | Relatório Final, Gráf. 117 "Potencial técnico de exportação… a partir de bagaço para o SIN", PDF 240 / impr. 239 [U2] | MWméd e MW | anual; rótulos nas pontas | **não** (potencial técnico + potência instalada) | texto (PDF 239): "aproximadamente 10 GW médios, em 2020", ">17 GW" de potência |
| PDE 2021 | 2012 | final publicado (consulta pública 24/09–31/10/2012, PDF 5) | 2012–2021 | Relatório Final, Gráf. 130 (PDF/impr. 303) e Gráf. 131 (PDF/impr. 304) [U3] | GWméd / MWméd | anual; rótulos nas pontas | **não** (potencial técnico; Gráf. 131 adiciona ACR e ACR+ACL contratados) | texto: ~10 GWméd em 2021; oferta adicional ~8,8 GWmed (PDF 303) |
| PDE 2022 | 2013 | final publicado; portaria n.v. | 2013–2022 | Relatório Final, Gráf. 137, PDF 296 / impr. 295 [U4] | GWméd | anual 2013–22; rótulos nas pontas | **não** (potencial técnico + ACR) | texto (PDF 295): "aproveitamento do bagaço de cana em 2022 permitiria ofertar 8,4 GWmed" |
| PDE 2023 | 2014 | final publicado; portaria n.v. | 2014–2023 | Relatório Final, Gráf. 139, PDF 291 / impr. 290 [U5] | GWMed | barras anuais 2014–23; rótulos 2014 e 2023 | **sim** para a "Curva de Conversão Baseada no Histórico" (1ª edição com essa curva); não para as outras | texto: em 2023, "entre 1,6 GWMéd e 7,7 GWMéd" (= ACR a potencial técnico). Rótulos: histórico 1,9 (2014) → 3,4 (2023); PT 5,6 → 7,7; ACR 1,4 → 1,6. Fator histórico calculado com dados de 2007–2013 (PDF 290) |
| PDE 2024 | 2015 | final publicado; portaria n.v. | 2015–2024 | Relatório Final, cap. Oferta de biocombustíveis, Gráf. 133, PDF/impr. 367 [U6] | GWméd | barras anuais 2015–24; rótulos 2015 e 2024 | **sim** (curva de conversão) | texto: em 2024, exportação "entre 1,8 GWméd e 7,1 GWméd" (ACR a PT). Rótulos: histórico 2,3 → 3,7; PT 5,6 → 7,1; ACR 1,4 → 1,8. Metodologia de referência citada pelos PDEs seguintes ("detalhada no PDE 2024") |
| PDE 2026 | 2017 | final publicado; portaria n.v. | 2017–2026 | Cap. 8 Oferta de Biocombustíveis (Cap8_Texto), Gráf. 8-3, PDF 14 / impr. 208 [U7]; ilustração do gráfico em Cap8_Graficos [U8] | GWméd | barras anuais 2016–26; rótulos 2016 e 2026 | **sim** ("Curva baseada no histórico") | texto (PDF 13 / impr. 207): PT "atinge 6,7 GWmédios" em 2026. Rótulos: histórico 2,8 → 4,1; PT 5,5 → 6,7; ACR 1,4 → 1,8 |
| PDE 2027 | 2018 (inferido: dados até out/2018) | final publicado; portaria n.v. | 2018–2027 | Cap. 8 (08 Oferta de Biocombustível_Texto), **Gráf. 8-7, PDF 13 / impr. 196** [U9] | GWméd | eixo anual 2017–27; rótulos 2017 e 2027 | **sim** (curva histórica) | calibração confirmada. Rótulos: histórico 2,4 → 4,1; PT 5,2 → 6,8; ACR 1,4 → 1,9. Texto (PDF 12 / impr. 195): PT "atinge 6,8 GWmédios" em 2027 |
| PDE 2029 | 2019 (inferido: dados até jul/2019) | final publicado; portaria n.v. | 2020–2029 | Cap. 8 Oferta de Biocombustíveis, Gráf. 8-7, PDF 13 / impr. 210 [U10]; versão "_Gráficos" [U11] | GWméd | barras anuais 2020–29; rótulos 2020 e 2029 | **sim** | texto (PDF 12 / impr. 209): PT "atinge 6,7 GWmédios" em 2029. Rótulos: histórico 2,7 → 4,4; PT 5,2 → 6,7; ACR 1,8 → 1,9 |
| PDE 2030 | 2021 (ficha "MME/EPE, 2021"; caderno de out/2020) | final publicado (versão pós-consulta pública); portaria n.v. | 2021–2030 | Relatório PDE 2030 (RevisaoPosCP_rv2), cap. 8, Gráf. 8-7, PDF 266 / impr. 260 [U12]; caderno "Oferta de Biocombustíveis", slide 13 [U13] | GWméd | barras anuais 2021–30; rótulos 2021 e 2030 | **sim** | texto (PDF 266): PT 6,5 GWmédios em 2030, "quase 2,3 GWmédios maior que… a curva baseada no histórico", o que implica cerca de 4,2. Rótulos: histórico 2,7 → 4,2; PT 5,3 → 6,5. Sem ACR no gráfico |
| PDE 2031 | 2022 (ficha "MME/EPE, 2022"; caderno de out/2021) | final publicado (pós-CP); portaria n.v. | 2022–2031 | Relatório PDE 2031 (RevisaoPosCP_rvFinal_v2), cap. 8, Gráf. 8-7, PDF/impr. 238 [U14]; caderno, slide 12 [U15] | GWméd | barras anuais 2021–31; rótulos 2021 e 2031 | **sim** | texto (PDF/impr. 237): "potencial técnico atinge 6,2 GWmédios para o ano de 2031, 2,1 GWmédios maior que… curva baseada no histórico". Rótulos: histórico 2,6 → 4,1; PT 5,2 → 6,2 |
| PDE 2032 | caderno dez/2022; relatório 2023 (n.v.) | publicado; relatório principal **não localizado** na página da EPE | 2023–2032 | **só o caderno** "PDE 2032 – Oferta de Biocombustíveis" (27/12/2022), slide 13 "Potencial de exportação de eletricidade gerada por bagaço", PDF/impr. 13 [U16] | GWméd | barras anuais 2022–32; rótulos 2022 e 2032 | **sim** | rótulos: histórico 2,5 → 4,1; PT 4,6 → 6,0. Não há valor no texto além das palhas e pontas (6,6–10,5 GWméd) |
| PDE 2034 | 2024 (cadernos set/2024) | aprovado (arquivo "PDE2034_Aprovado.pdf"); nº da portaria n.v. | 2025–2034 | Relatório aprovado, cap. 8 Oferta de Biocombustíveis, **Figura 8-12**, PDF/impr. 323 [U17]; caderno, slide 17 [U18] | GWméd | barras anuais 2024–34; rótulos 2024 e 2034 | **sim** | texto (PDF/impr. 322): "potencial técnico atinge 5,8 GWmed para o ano de 2034, 1,9 GWmed maior que… curva baseada no histórico", o que implica cerca de 3,9. Rótulos: histórico 2,7 → 3,9; PT 5,2 → 5,8 |
| **PDE 2035 (edição vigente)** | estudos concluídos dez/2025; relatório final na página da EPE | **aprovado: Portaria MME nº 923** (30/06/2026 segundo a página da EPE; "1º de julho de 2026" segundo o relatório, PDF 15) | 2026–2035 | (a) Relatório Final, cap. 8, **Figura 8-13, PDF/impr. 304** [U19]; (b) Caderno de Oferta de Biocombustíveis (CA-EPE-DPG-SDB-2025-08, out/2025), slide 19 [U20]; (c) **NT EPE/DPG/SDB/009/2025**, Gráf. 14 (PDF 26 / impr. 19) e Gráf. 15 (PDF 27 / impr. 20) [U21] | GWméd / GWm | (a) e (b): barras anuais 2025–35, rótulos 2025 e 2035. (c): anual 2026–35, 3 cenários, rótulos 2026 e 2035 | **sim** (curva histórica / "montante injetado ao SIN") | **Divergência interna.** (a) texto: PT 5,9 GWmed em 2035, "2,5 GWmed maior que… curva baseada no histórico", o que implica cerca de 3,4. Rótulos de (a) e (b): histórico 2,4 → 3,4; PT 5,3 → 5,9. (c) texto (impr. 19): "montante injetado ao SIN no ano de 2035 é de 4,2 GWm, 4,0 GWm e 3,8 GWm" (alto/médio/baixo), com 2026 = 2,9. PT 5,6–6,2 GWm em 2035 (impr. 19–20). Fator histórico 36,94 kWh/tc (2025) a 47,65 kWh/tc (2035); PT 69,86 kWh/tc (nota 27) |
| PDE 2036 | out/2026 (Relatório Síntese rev3, 08/10/2026; caderno 28/10/2026) | **em consulta pública**: Portaria SNTEP/MME nº 3.246, de 07/10/2026 (DOU 08/10/2026), 30 dias a partir da publicação [U24] | 2027–2036 | Caderno de Biocombustíveis e Combustíveis Sintéticos, slide 20, PDF/impr. 20 [U22]; Relatório Síntese, **Figura 3-50**, PDF/impr. 134 [U23] | GWméd | caderno: anual 2026–36, rótulos 2026 e 2036. Síntese: rótulos bienais 2026, 2028, …, 2036 | **sim** (curva histórica) | rótulos na Síntese: histórico 2,8 / 3,0 / 3,2 / 3,4 / 3,7 / 4,0 e PT 5,4 / 5,5 / 5,6 / 5,6 / 5,7 / 5,8 (2026→2036). Caderno: histórico 2,8 → 4,0; PT 5,4 → 5,8. Fora do horizonte 2015–2025 |

"n.v." = não verificado. "Comparável" significa compatível em conceito com a energia exportada para a rede, não identidade metodológica (ver ressalvas abaixo).

## Notas por edição

- **PDE 2019 a 2022:** só há "potencial técnico" (todo o bagaço com o fator de exportação das usinas vencedoras de leilões: 78,51; 77,87; 77,14 e 73,7 kWh/tc, respectivamente) contra a energia contratada no ACR. Não existe curva de exportação tendencial, por isso essas edições não servem como projeção comparável. PDE 2019 e 2020 entram no escopo pelo horizonte (2010–2019 e 2011–2020), mas foram examinados só superficialmente.
- **PDE 2023:** é a primeira edição com a "curva de conversão baseada no histórico". A EPE calculou o fator kWh/tc de 2007 a 2013 e adotou "o menor crescimento anual observado" (PDF 290). Esse padrão (PT, curva histórica e ACR) se repete até o PDE 2036.
- **PDE 2024:** mesma metodologia (fator histórico 2007–2014); as edições seguintes citam o PDE 2024 (EPE, 2015) como referência metodológica.
- **PDE 2026, 2027 e 2029:** capítulos separados por tópico. O arquivo "_Gráficos" de cada capítulo traz só o gráfico em resolução maior, sem tabela de dados. No PDE 2029 o rótulo 1,9 de 2029 é do ACR, não da curva histórica (conferido na imagem).
- **PDE 2030 e 2031:** o relatório principal (cap. 8) e o caderno temático trazem o mesmo gráfico. A partir daqui o ACR sai do gráfico, embora a nota "PROINFA incluso no ACR" continue.
- **PDE 2032:** na página da EPE só há cadernos temáticos; não encontrei o relatório final consolidado. A fonte usada é o caderno de biocombustíveis.
- **PDE 2034:** o relatório aprovado chama o gráfico de "Figura 8-12". As palhas e pontas aparecem como 6,4–10,1 GWmed no relatório (PDF 322) e 6,5–10,2 no caderno (slide 17).
- **PDE 2035:** há três documentos com números diferentes para a curva histórica em 2035: cerca de 3,4 GWmed no relatório aprovado e no caderno, contra 3,8–4,2 GWm na NT 009/2025. A NT é posterior (cita dados de dez/2025), usa três cenários de crescimento e o termo "injetado ao SIN". A nota 27 da NT diz que a metodologia "contabiliza todo o parque sucroenergético nacional, incluindo toda a cana processada no País e toda a energia exportada pelo setor". Pela regra pedida, o PDE 2035 continua sendo a edição vigente, porque o PDE 2036 ainda não foi aprovado. O caderno também afirma: "Biomassa da cana representa cerca de 80% da bioeletricidade".
- **PDE 2036:** é edição **em consulta**. O Relatório Síntese foi divulgado para consulta pública pela Portaria SNTEP/MME 3.246/2026, com 30 dias para contribuições contados de 08/10/2026. Não encontrei portaria de aprovação; a página da EPE fala só em consulta pública.

### Ressalvas de comparabilidade com a série UNICA/CCEE (bagaço + palha, geração para a rede)

1. **Nome da curva:** o gráfico é intitulado "gerada por bagaço", mas a curva histórica é calibrada na energia exportada por todo o setor sucroenergético. Na prática, portanto, inclui a palha queimada junto com o bagaço. O potencial das palhas e pontas é estimado separadamente, como adicional.
2. **Âmbito:** a curva histórica é exportação líquida ao SIN. Não inclui autoconsumo, e as edições não indicam se inclui sistemas isolados ou geração distribuída.
3. **Unidade:** em GWméd (média anual). Para converter para GWh é preciso multiplicar por 8.760 ou 8.784 h; 22.604 GWh em 2020 (ano bissexto) equivalem a cerca de 2,57 GWméd.
4. **Ano de partida:** o primeiro ano dos gráficos costuma ser estimativa e não dado realizado. Exemplos: PDE 2030 parte de 2,7 em 2021 e PDE 2031 de 2,6 em 2021; a NT 009/2025 parte de 2,9 em 2026.

## Segunda fonte para o valor realizado de 2020

- **EPE, Análise de Conjuntura dos Biocombustíveis – ano 2020** (NT EPE-DPG-SDB-2021-03), PDF 33 / impr. 26 [U25]: "As usinas sucroenergéticas injetaram no SIN **2,6 GWméd**, 0,8% superior ao verificado em 2019". A participação da energia exportada da cana na matriz elétrica em 2020 foi de 3,5%. A fonte declarada é a CCEE. 2,6 GWméd × 8.784 h ≈ 22,8 TWh, consistente com os 22.604 GWh da UNICA dado o arredondamento. O Gráfico 26 da edição de 2021 mostra autoconsumo e exportação de 2014 a 2021, mas só como gráfico.
- **EPE, Análise de Conjuntura – ano 2021** (NT EPE-DPG-SDB-2022-02), PDF 31 / impr. 23 [U26]: 2,3 GWméd em 2021, "12% inferior ao verificado em 2020".
- **BEN:** não consultado nesta etapa. Pelo que se sabe, o BEN publica geração por fonte, incluindo autoprodução, e não exportação ao SIN; isso não foi verificado.

## URLs abertas (acesso em 2026-11-26)

Páginas de listagem e das edições:
- https://www.epe.gov.br/pt/publicacoes-dados-abertos/publicacoes
- https://www.epe.gov.br/pt/publicacoes-dados-abertos/publicacoes/plano-decenal-de-expansao-de-energia-pde
- https://www.epe.gov.br/pt/publicacoes-dados-abertos/publicacoes/plano-decenal-de-expansao-de-energia-AAAA, para AAAA = 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027, 2028, 2029, 2030, 2031, 2032, 2033, 2034, 2035, 2036. Também testei variações de slug (`-pde-AAAA`, `pde-AAAA`), que devolvem HTTP 200 genérico.
- https://www.epe.gov.br/pt/publicacoes-dados-abertos/publicacoes/analise-de-conjuntura-dos-biocombustiveis (e os sufixos `-2020` e `-2021`)

PDFs (prefixo `https://www.epe.gov.br/sites-pt/publicacoes-dados-abertos/publicacoes/PublicacoesArquivos/`):
- [U1] publicacao-52/topico-89/Relatório Final do PDE 2019.pdf
- [U2] publicacao-51/topico-88/Relatório Final do PDE 2020.pdf
- [U3] publicacao-50/topico-87/Relatório Final do PDE 2021.pdf
- [U4] publicacao-49/topico-86/Relatório Final do PDE 2022.pdf
- [U5] publicacao-47/topico-85/Relatório Final do PDE 2023.pdf
- [U6] publicacao-45/topico-79/Relatório Final do PDE 2024.pdf
- [U7] publicacao-40/topico-74/Cap8_Texto.pdf (também baixados publicacao-40/PDE2026.pdf, o relatório completo, e [U8] publicacao-40/topico-74/Cap8_Graficos.pdf)
- [U9] publicacao-332/topico-431/08 Oferta de Biocombustível_Texto.pdf (+ publicacao-332/topico-431/Cap08_Gráficos.pdf)
- [U10] publicacao-423/topico-487/08 Oferta de Biocombustíveis.pdf; [U11] publicacao-423/topico-487/08 Oferta de Biocombustíveis _Gráficos.pdf
- [U12] publicacao-490/PDE 2030_RevisaoPosCP_rv2.pdf; [U13] publicacao-490/topico-522/PDE 2030 - Oferta de Biocombustiveis.pdf
- [U14] publicacao-607/topico-637/PDE 2031_RevisaoPosCP_rvFinal_v2.pdf; [U15] publicacao-607/topico-591/PDE 2031 - Oferta de Biocombustiveis_06dez2021.pdf
- [U16] publicacao-689/topico-640/PDE 2032 - Oferta de Biocombustiveis_27dez2022_envio.pdf
- [U17] publicacao-804/topico-758/PDE2034_Aprovado.pdf; [U18] publicacao-804/topico-709/PDE2034_Caderno de Oferta de Biocombustíveis_2024-09-24.pdf
- [U19] https://www.epe.gov.br/sites-pt/publicacoes-dados-abertos/publicacoes/Documents/PDE%202035_Relat%c3%b3rio%20Final_Envio%20MME_2026-11-05_rev4.pdf
- [U20] publicacao-894/CA-EPE-DPG-SDB-2025-08_Caderno de Oferta de Biocombustíveis_PDE2035_Final (20102025).pdf
- [U21] publicacao-255/topico-797/NT-EPE-DPG-SDB-2025-09_Cenarios_de_oferta_de_etanol_2035.pdf
- [U22] publicacao-982/topico-851/PDE 2036_Caderno de Biocombustíveis e Combustíveis Sintéticos_v1_2026-10-28.pdf
- [U23] publicacao-982/topico-860/PDE 2036_Relatório Síntese_rev3_2026-10-08.pdf
- [U24] publicacao-982/topico-861/Portaria SNTEP MME nº 3.246, de 7 de outubro 2026.pdf
- [U25] publicacao-615/NT-EPE-DPG-SDB-2021-03_Analise_de_Conjuntura_dos_Biocombustiveis_ano_2020.pdf
- [U26] publicacao-688/NT-EPE-DPG-SDB-2022-02_Analise_de_Conjuntura_dos_Biocombustiveis_2021.pdf

As URLs exatas, codificadas, estão em `data/pde_sources/download_log.txt`; a lista completa de links de PDF por edição está em `data/pde_sources/pdf_links.txt`.

## Não encontrado / dúvidas

1. **PDE 2025, 2028 e 2033 não existem.** As páginas `...-2025`, `...-2028` e `...-2033` devolvem um modelo genérico sem conteúdo nem PDFs, e essas edições não aparecem na listagem. A sequência real é 2019, 2020, 2021, 2022, 2023, 2024, 2026, 2027, 2029, 2030, 2031, 2032, 2034, 2035, 2036. **Também não há PDE 2018** (página genérica). Existem páginas de PDE 2015, 2016 e 2017, com horizontes até 2015/2016/2017, que não foram examinadas.
2. **Portarias de aprovação das edições 2019–2034:** não verifiquei número nem data; os relatórios não as citam nas páginas iniciais. O status "final publicado" vem só do relatório final ou versão pós-consulta pública na página da EPE.
3. **Data da Portaria MME 923/2026 (PDE 2035):** a página da EPE diz 30/06/2026 e o relatório final (PDF 15) diz 1º/07/2026. O PDF do relatório tem "Envio MME_2026-11-05_rev4" no nome, ou seja, é posterior à aprovação. Não consultei o DOU.
4. **Fim da consulta pública do PDE 2036:** calculado (30 dias a partir de 08/10/2026, por volta de 07/11/2026), não confirmado na página do MME. Não encontrei aprovação até 26/11/2026.
5. **PDE 2032:** relatório final consolidado não localizado; não sei se existe uma "Figura 8-x" equivalente nele.
6. **Anos de publicação de PDE 2027 e 2029:** inferidos do conteúdo (dados até out/2018 e jul/2019); a ficha catalográfica dos relatórios completos não foi baixada.
7. **Atribuição dos rótulos do PDE 2020 (Gráf. 117) e do PDE 2021 (Gráf. 131):** feita só pela camada de texto, sem conferência visual. Irrelevante para a comparação porque são potencial técnico ou contratos.
8. **Divergência no PDE 2035 (cerca de 3,4 GWmed no relatório aprovado contra 3,8–4,2 GWm na NT 009/2025):** não está explicada nos documentos. Precisa de decisão sobre qual usar como "projeção vigente".
9. **Natureza dos dados por trás das barras:** em nenhuma edição encontrei tabela de valores anuais da curva histórica impressa no PDF; os arquivos "_Gráficos" são só imagens. Pode haver planilhas de dados de figuras nas páginas dos PDEs recentes (o PDE 2035 menciona "Dados de figuras, tabelas… disponíveis na página do PDE"); não procurei.
