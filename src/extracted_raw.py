"""Dados extraídos da tabela de preços nº 27 (Oficina Modelo Móveis, fictícia), COMO ESTÃO IMPRESSOS.

Camada 1 do pipeline (extração): nada é corrigido aqui. Correções, promoções e
dúvidas são tratadas na camada 2 (rules.py) e na revisão humana.

Formato de cada linha:
  (codigo, produto, configuracao, medidas_cm, variacao, preco_impresso, pagina)
`preco_impresso` é o texto exatamente como aparece no PDF ("1.389,00", "sob consulta", "—").
"""

GRADES = ["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Couro"]


def _estofado(codigo, produto, config, medidas, precos, pagina):
    return [(codigo, produto, config, medidas, g, p, pagina) for g, p in zip(GRADES, precos)]


RAW = []

# --- Estofados (páginas 2 e 3) -------------------------------------------------
RAW += _estofado("JAT-01", "Sofá Jatobá", "2 lugares", "180 × 95 × 80",
                 ["9.870,00", "10.540,00", "11.620,00", "12.380,00", "15.900,00"], 2)
RAW += _estofado("JAT-02", "Sofá Jatobá", "3 lugares", "220 × 95 × 80",
                 ["12.950,00", "1.389,00", "15.210,00", "16.240,00", "20.850,00"], 2)
RAW += _estofado("JAT-03", "Sofá Jatobá", "3 lugares com chaise", "280 × 160 × 80",
                 ["17.480,00", "18.750,00", "20.530,00", "21.920,00", "28.140,00"], 2)
RAW += _estofado("CAM-01", "Poltrona Cambará", "Única", "78 × 82 × 95",
                 ["4.290,00", "4.580,00", "5.040,00", "—", "7.490,00"], 2)
RAW += _estofado("ING-01", "Poltrona Ingá", "Com braços", "75 × 80 × 78",
                 ["3.690,00", "3.940,00", "4.340,00", "4.630,00", "5.950,00"], 2)
RAW += _estofado("ING-02", "Poltrona Ingá", "Sem braços", "62 × 80 × 78",
                 ["3.150,00", "3.360,00", "3.700,00", "3.950,00", "5.080,00"], 2)
RAW += _estofado("ARO-01", "Chaise Aroeira", "Única", "165 × 70 × 85",
                 ["6.120,00", "6.540,00", "7.200,00", "7.690,00", "9.880,00"], 2)
RAW += _estofado("IPE-01", "Sofá Ipê (modular)", "Módulo de canto", "100 × 100 × 75",
                 ["5.980,00", "6.390,00", "7.040,00", "7.510,00", "sob consulta"], 2)
RAW += _estofado("IPE-02", "Sofá Ipê (modular)", "Módulo central", "90 × 100 × 75",
                 ["4.870,00", "5.200,00", "5.730,00", "6.110,00", "7.860,00"], 2)
RAW += _estofado("IPE-03", "Sofá Ipê (modular)", "Módulo chaise", "90 × 160 × 75",
                 ["6.640,00", "7.090,00", "7.810,00", "8.340,00", "10.720,00"], 3)
RAW += _estofado("IPE-04", "Sofá Ipê (modular)", "Pufe do módulo", "90 × 90 × 42",
                 ["2.380,00", "2.540,00", "2.800,00", "2.990,00", "3.840,00"], 3)
RAW += _estofado("PER-01", "Sofá Peroba", "2 lugares", "170 × 90 × 82",
                 ["8.640,00", "9.230,00", "10.170,00", "10.860,00", "13.960,00"], 3)
RAW += _estofado("PER-02", "Sofá Peroba", "3 lugares", "210 × 90 × 82",
                 ["10.980,00", "11.730,00", "12.920,00", "13.800,00", "17.730,00"], 3)
RAW += _estofado("SEI-01", "Pufe Seixo", "Redondo Ø 50", "50 × 50 × 42",
                 ["1.240,00", "1.320,00", "1.460,00", "1.560,00", "2.010,00"], 3)
RAW += _estofado("SEI-02", "Pufe Seixo", "Redondo Ø 70", "70 × 70 × 42",
                 ["1.690,00", "1.800,00", "1.990,00", "2.120,00", "2.730,00"], 3)

# --- Mesas, cadeiras e aparadores (página 4) ----------------------------------
RAW += [
    ("BAS-180", "Mesa de jantar Basalto", "180 × 90 × 76", "180 × 90 × 76", "Freijó", "6.850,00", 4),
    ("BAS-180", "Mesa de jantar Basalto", "180 × 90 × 76", "180 × 90 × 76", "Nogueira", "7.320,00", 4),
    ("BAS-180", "Mesa de jantar Basalto", "180 × 90 × 76", "180 × 90 × 76", "Laca off-white", "6.240,00", 4),
    ("BAS-220", "Mesa de jantar Basalto", "220 × 100 × 76", "220 × 100 × 76", "Freijó", "8.190,00", 4),
    ("BAS-220", "Mesa de jantar Basalto", "220 × 100 × 76", "220 × 100 × 76", "Nogueira", "8.760,00", 4),
    ("BAS-220", "Mesa de jantar Basalto", "220 × 100 × 76", "220 × 100 × 76", "Laca off-white", "7.450,00", 4),
    ("SAL-01", "Cadeira Sálvia", "—", "48 × 55 × 82", "Freijó, tecido Grade 1", "1.890,00", 4),
    ("SAL-01", "Cadeira Sálvia", "—", "48 × 55 × 82", "Freijó, tecido Grade 2", "2.040,00", 4),
    ("SAL-01", "Cadeira Sálvia", "—", "48 × 55 × 82", "Freijó, couro", "2.380,00", 4),
    ("SAL-01", "Cadeira Sálvia", "—", "48 × 55 × 82", "Nogueira, tecido Grade 1", "1.990,00", 4),
    ("SAL-01", "Cadeira Sálvia", "—", "48 × 55 × 82", "Nogueira, tecido Grade 2", "2.140,00", 4),
    ("SAL-01", "Cadeira Sálvia", "—", "48 × 55 × 82", "Nogueira, couro", "2.480,00", 4),
    ("QUA-45", "Mesa lateral Quartzo", "—", "Ø 45 × 55", "Mármore branco", "2.480,00", 4),
    ("QUA-45", "Mesa lateral Quartzo", "—", "Ø 45 × 55", "Mármore Marquina", "2.690,00", 4),
    ("QUA-45", "Mesa lateral Quartzo", "—", "Ø 45 × 55", "Travertino", "2.350", 4),  # sem centavos no PDF
    # Banqueta Alecrim 65 cm Freijó* traz DOIS valores na mesma linha: 1.650,00 e 1.390,00
    ("ALE-65", "Banqueta Alecrim", "Assento a 65 cm (balcão)", "assento 65", "Freijó*", "1.650,00 | 1.390,00", 4),
    ("ALE-65", "Banqueta Alecrim", "Assento a 65 cm (balcão)", "assento 65", "Preto fosco", "1.480,00", 4),
    ("ALE-75", "Banqueta Alecrim", "Assento a 75 cm (bar)", "assento 75", "Freijó", "1.720,00", 4),
    ("ALE-75", "Banqueta Alecrim", "Assento a 75 cm (bar)", "assento 75", "Preto fosco", "1.560,00", 4),
    ("ARD-160", "Aparador Ardósia", "—", "160 × 45 × 80", "Freijó", "5.980,00", 4),
    ("ARD-160", "Aparador Ardósia", "—", "160 × 45 × 80", "Nogueira", "6.420,00", 4),
    ("ARD-160", "Aparador Ardósia", "—", "160 × 45 × 80", "Laca colorida", "sob consulta", 4),
]

# --- Lançamentos 2027 (página 5, layout diferente: células soltas no texto) ------
RAW += [
    ("JUC-01", "Poltrona Juçara", "Única", "80 × 85 × 90", "Grade 1", "5.290,00", 5),
    ("JUC-01", "Poltrona Juçara", "Única", "80 × 85 × 90", "Grade 2", "5.640,00", 5),
    ("JUC-01", "Poltrona Juçara", "Única", "80 × 85 × 90", "Grade 3", "6.180,00", 5),
    ("JUC-01", "Poltrona Juçara", "Única", "80 × 85 × 90", "Grade 4", "-", 5),
    ("JUC-01", "Poltrona Juçara", "Única", "80 × 85 × 90", "Couro", "7.350,00", 5),
    ("CAL-01", "Mesa de centro Calcário", "—", "100 × 60 × 35", "Freijó", "3.780,00", 5),
    ("CAL-01", "Mesa de centro Calcário", "—", "100 × 60 × 35", "Travertino", "4.250,00", 5),
]

# Texto da seção "Correções desta edição" (página 4), transcrito:
ERRATA_TEXT = [
    "Poltrona Cambará (CAM-01), couro: R$ 7.940,00. O valor impresso na página 2 está errado.",
    "Mesa lateral Quartzo em Travertino (QUA-45) sai de linha em 31/03/2027. Pedidos aceitos até essa data.",
    "Banqueta Alecrim 65 cm em Freijó (ALE-65): depois de 31/01/2027, volta a valer R$ 1.650,00.",
]

CONDICOES = [
    "Preços em R$ por unidade, SEM IPI. IPI de 5% destacado na nota fiscal.",
    "Preços para entrega na cidade do Rio de Janeiro; outras cidades: frete cotado à parte.",
    "Produção: 45 dias úteis após confirmação do pedido e pagamento do sinal.",
    "Pagamento: 30% de sinal e o restante na entrega; 3% de desconto à vista.",
    "Tecido do cliente (COM): preço da Grade 1 + 8%; cliente envia 10% a mais de tecido.",
    "Medidas em cm (L × P × A), variação de até 2 cm.",
    "Preços sujeitos a alteração sem aviso; vale a tabela vigente na data do pedido.",
    "Vigência a partir de 04/01/2027; substitui a tabela nº 26.",
    "Almofadas decorativas não inclusas nos estofados.",
]
