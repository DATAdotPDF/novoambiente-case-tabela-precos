"""Gera o deck de apresentação do case (python-pptx)."""
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

sys.path.insert(0, os.path.dirname(__file__))
import rules  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "output", "Case_Novo_Ambiente_Pedro_Ferreira.pptx")

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
TEAL = RGBColor(0x0E, 0x8A, 0x7D)
ORANGE = RGBColor(0xD9, 0x6B, 0x1E)
GRAY = RGBColor(0x59, 0x59, 0x59)
LIGHT = RGBColor(0xF2, 0xF5, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def box(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1.25)
    s.shadow.inherit = False
    return s


def text(slide, x, y, w, h, content, size=18, bold=False, color=GRAY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, shape=None):
    tb = shape or slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    items = content if isinstance(content, list) else [content]
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = it
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = "Calibri"
        p.space_after = Pt(6)
    return tb


def slide_base(title, subtitle=None):
    s = prs.slides.add_slide(BLANK)
    box(s, 0, 0, 13.333, 1.15, fill=NAVY)
    text(s, 0.6, 0.18, 12.2, 0.8, title, size=30, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    if subtitle:
        text(s, 0.6, 1.25, 12.2, 0.6, subtitle, size=16, color=TEAL, bold=True)
    return s


def bullets(slide, x, y, w, h, items, size=18):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = "•  " + it
        r.font.size = Pt(size)
        r.font.color.rgb = GRAY
        r.font.name = "Calibri"
        p.space_after = Pt(8)
    return tb


def card(slide, x, y, w, h, title, items, color=TEAL, size=15):
    box(slide, x, y, w, h, fill=LIGHT, line=None)
    box(slide, x, y, 0.09, h, fill=color)
    text(slide, x + 0.25, y + 0.1, w - 0.4, 0.45, title, size=18, bold=True, color=color)
    bullets(slide, x + 0.25, y + 0.6, w - 0.45, h - 0.7, items, size=size)


# ---------------- 1. capa ----------------
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 7.5, fill=NAVY)
box(s, 0.8, 3.55, 1.6, 0.06, fill=TEAL)
text(s, 0.8, 1.6, 11.5, 1.9, ["Da tabela de preços em PDF", "à planilha conferida"], size=44, bold=True, color=WHITE)
text(s, 0.8, 3.8, 11.5, 0.6, "Case prático · Analista de IA e Automação de Processos · Novo Ambiente", size=20, color=WHITE)
text(s, 0.8, 4.4, 11.5, 0.6, "Pedro Dutra Ferreira", size=20, bold=True, color=TEAL)
text(s, 0.8, 6.5, 11.5, 0.5, "Discovery · Desenho da solução · Protótipo funcionando sobre o PDF de exemplo", size=14, color=WHITE)

# ---------------- 2. problema ----------------
s = slide_base("O problema e o que eu proponho mudar")
card(s, 0.6, 1.6, 5.9, 4.7, "Hoje", [
    "Todo mês chegam tabelas de preço em PDF, cada uma num formato.",
    "Alguém confere e digita os preços.",
    "Risco: erro de digitação, atraso na publicação, dependência de uma pessoa.",
    "O erro só aparece depois, quando um pedido sai com o preço errado.",
], color=ORANGE, size=17)
card(s, 6.8, 1.6, 5.9, 4.7, "Proposta", [
    "Tirar a digitação, não a conferência.",
    "IA lê e estrutura; código valida; pessoa decide só o que é duvidoso.",
    "Nada duvidoso entra como certo: vira \"REVISAR\" com o valor impresso ao lado.",
    "Resultado: planilha pronta para o sistema + lista curta de exceções.",
], color=TEAL, size=17)
text(s, 0.6, 6.5, 12, 0.5, "Antes de construir qualquer coisa, eu mediria o processo atual (próximos slides).", size=15, color=NAVY, bold=True)

# ---------------- 3. discovery: quem ----------------
s = slide_base("Discovery (1/2): quem eu entrevistaria", "Começo por quem faz o trabalho hoje e por quem sofre quando o preço sai errado")
rows = [
    ("Quem digita hoje (compras)", "Como abre cada PDF? O que olha primeiro? Quais erros já viu? Quanto tempo leva uma tabela?"),
    ("Financeiro / fiscal", "Como o IPI e as condições (desconto à vista, sinal) entram no preço final? Quem aprova mudança de preço?"),
    ("Dono do sistema (ERP / TI)", "Qual é o formato de importação? Existe cadastro de código? Dá para versionar preço por vigência?"),
    ("Comercial / vendas", "Já vendeu com preço errado? Quanto custou? Quão rápido precisa do preço novo?"),
    ("1 ou 2 fornecedores", "Mandam tabela nativa ou escaneada? Têm planilha de origem? Costumam publicar errata?"),
]
tbl = s.shapes.add_table(len(rows) + 1, 2, Inches(0.6), Inches(1.95), Inches(12.1), Inches(4.6)).table
tbl.columns[0].width, tbl.columns[1].width = Inches(3.7), Inches(8.4)
for j, h in enumerate(["Quem", "O que eu quero descobrir"]):
    c = tbl.cell(0, j)
    c.text = h
    c.fill.solid(); c.fill.fore_color.rgb = NAVY
    for p in c.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(16); r.font.bold = True; r.font.color.rgb = WHITE
for i, (a, b) in enumerate(rows, 1):
    for j, t in enumerate((a, b)):
        c = tbl.cell(i, j)
        c.text = t
        c.fill.solid(); c.fill.fore_color.rgb = LIGHT if i % 2 else WHITE
        for p in c.text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(15); r.font.color.rgb = GRAY; r.font.bold = (j == 0)

# ---------------- 4. discovery: medir ----------------
s = slide_base("Discovery (2/2): o que eu mediria antes de automatizar", "Sem baseline não há como provar ganho. Estes números eu levanto; não assumo nenhum.")
card(s, 0.6, 1.95, 4.0, 4.6, "Volume e formato", [
    "Tabelas por mês e nº de fornecedores",
    "Linhas (itens x variações) por tabela",
    "% em PDF nativo x escaneado",
    "% que traz errata, promoção ou \"sob consulta\"",
], color=NAVY, size=15)
card(s, 4.8, 1.95, 4.0, 4.6, "Esforço e qualidade", [
    "Minutos de digitação + conferência por tabela",
    "Taxa de erro hoje (itens errados / itens)",
    "Retrabalho: correções depois de publicado",
    "Tempo da chegada do PDF até o preço no sistema",
], color=TEAL, size=15)
card(s, 9.0, 1.95, 3.7, 4.6, "Custo do erro", [
    "Pedidos emitidos com preço errado",
    "Margem perdida ou cliente reembolsado",
    "Horas de gente sênior apagando incêndio",
    "Meta de sucesso definida com o gestor",
], color=ORANGE, size=15)

# ---------------- 5. desenho ----------------
s = slide_base("Desenho da solução", "Cinco etapas; a pessoa só entra onde há dúvida ou decisão")
etapas = [
    ("1. Entrada", "PDF chega por e-mail ou pasta. Versão e fornecedor registrados.", NAVY),
    ("2. Extração", "Texto do PDF (ou OCR se escaneado). IA estrutura os layouts variáveis.", TEAL),
    ("3. Normalização", "Regras: moeda, errata, promoção, \"sob consulta\", indisponível.", TEAL),
    ("4. Validação", "Checagens por código: ordem das grades, formato, datas, contagem.", ORANGE),
    ("5. Revisão + saída", "Humano resolve só as exceções. Planilha limpa vai ao sistema.", NAVY),
]
x = 0.45
for i, (t, d, col) in enumerate(etapas):
    b = box(s, x, 2.2, 2.35, 2.7, fill=col, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x + 0.12, 2.3, 2.1, 0.5, t, size=18, bold=True, color=WHITE)
    text(s, x + 0.12, 2.9, 2.1, 1.9, d, size=14, color=WHITE)
    if i < len(etapas) - 1:
        a = box(s, x + 2.38, 3.35, 0.3, 0.4, fill=GRAY, shape=MSO_SHAPE.RIGHT_ARROW)
    x += 2.6
box(s, 0.45, 5.35, 12.4, 1.2, fill=LIGHT)
text(s, 0.65, 5.42, 12.0, 1.1, [
    "Transversal: log de auditoria (o que veio do PDF x o que foi corrigido x quem aprovou) e diff contra a tabela anterior (aqui: nº 27 substitui a nº 26).",
    "Cada linha guarda o valor impresso original ao lado do valor final.",
], size=15, color=NAVY)

# ---------------- 6. IA x humano ----------------
s = slide_base("Onde entra a IA, o código e a pessoa")
card(s, 0.6, 1.6, 4.0, 5.1, "IA (modelo de linguagem)", [
    "Ler layouts diferentes sem template por fornecedor",
    "Ligar a nota de rodapé (*) e a errata ao item certo",
    "Estruturar: produto, variação, preço",
    "Propor hipóteses (ex.: dígito perdido), nunca aplicar",
], color=TEAL, size=15)
card(s, 4.8, 1.6, 4.0, 5.1, "Código (determinístico)", [
    "Converter \"1.389,00\" em número",
    "Checar ordem Grade 1 <= 2 <= 3 <= 4 <= Couro",
    "Aplicar a errata e datas de vigência",
    "Contar linhas esperadas x geradas, testes automáticos",
], color=NAVY, size=15)
card(s, 9.0, 1.6, 3.7, 5.1, "Pessoa", [
    "Preço duvidoso (lista \"Revisão humana\")",
    "\"Sob consulta\": pedir cotação",
    "Virada de promoção (31/01)",
    "Aprovar a publicação",
], color=ORANGE, size=15)

# ---------------- 7. protótipo ----------------
rows_ = rules.run()
from collections import Counter
cnt = Counter(r.status for r in rows_)
s = slide_base("Protótipo rodando no PDF de exemplo",
               f"{len(rows_)} linhas de preço · {cnt[rules.OK]} OK · {len(rows_) - cnt[rules.OK]} com tratamento especial · 0 preços inventados")
pegadinhas = [
    ("JAT-02 · Grade 2", "Impresso 1.389,00 (dígito perdido)", "Quebra a ordem das grades. Preço em branco + sugestão 13.890,00 para confirmar"),
    ("CAM-01 · Couro", "Impresso 7.490,00", "Errata da p.4: vale 7.940,00. Aplicado, valor original mantido ao lado"),
    ("ALE-65 · Freijó*", "Dois valores na mesma linha", "Promoção 1.390,00 até 31/01/2027; regular 1.650,00 depois (duas linhas)"),
    ("QUA-45 · Travertino", "Impresso 2.350 (sem centavos)", "Possível corte na extração: REVISAR. Errata: sai de linha em 31/03/2027"),
    ("IPE-01 couro · ARD-160 laca", "\"sob consulta\"", "Preço vazio, status SOB CONSULTA. Não vira zero"),
    ("CAM-01 e JUC-01 · Grade 4", "Traço no PDF", "Indisponível: não gera linha de preço"),
    ("Lançamentos (p.5)", "Layout diferente, células soltas", "Itens incluídos após o fechamento da tabela: JUC-01 e CAL-01 (6 linhas) tratados à parte"),
]
tbl = s.shapes.add_table(len(pegadinhas) + 1, 3, Inches(0.5), Inches(1.95), Inches(12.3), Inches(4.8)).table
for j, w in enumerate((2.9, 3.2, 6.2)):
    tbl.columns[j].width = Inches(w)
for j, h in enumerate(["Item", "O que está no PDF", "Como o pipeline tratou"]):
    c = tbl.cell(0, j); c.text = h
    c.fill.solid(); c.fill.fore_color.rgb = NAVY
    for p in c.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = WHITE
for i, row in enumerate(pegadinhas, 1):
    for j, t in enumerate(row):
        c = tbl.cell(i, j); c.text = t
        c.fill.solid(); c.fill.fore_color.rgb = LIGHT if i % 2 else WHITE
        for p in c.text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(12); r.font.color.rgb = GRAY; r.font.bold = (j == 0)

# ---------------- 8. riscos ----------------
s = slide_base("Riscos e como eu controlo cada um")
card(s, 0.6, 1.6, 6.0, 2.45, "Erro silencioso da IA", [
    "Validação por código + status por linha + valor impresso ao lado",
    "Amostra conferida por pessoa no piloto; meta de acerto por campo",
], color=ORANGE, size=14)
card(s, 6.8, 1.6, 5.9, 2.45, "PDF escaneado ou fornecedor novo", [
    "OCR + revisão reforçada na primeira tabela de cada fornecedor",
    "Regras por fornecedor só quando o ganho justificar",
], color=NAVY, size=14)
card(s, 0.6, 4.25, 6.0, 2.45, "Dados comerciais sensíveis", [
    "Processar em ambiente controlado, com acesso restrito e log",
    "Combinar com TI/jurídico antes de usar serviço externo",
], color=TEAL, size=14)
card(s, 6.8, 4.25, 5.9, 2.45, "Mudança de tabela", [
    "Diff contra a versão anterior mostra o que mudou de verdade",
    "Vigência e promoções guardadas como datas, não como texto",
], color=ORANGE, size=14)

# ---------------- 9. plano ----------------
s = slide_base("Plano 30 · 60 · 90 dias")
card(s, 0.6, 1.6, 4.0, 4.9, "Até 30 dias", [
    "Entrevistas e baseline (slide 4)",
    "Mapear 2 fornecedores e o formato de importação do sistema",
    "Ajustar o protótipo e definir a meta de acerto com o gestor",
], color=NAVY, size=15)
card(s, 4.8, 1.6, 4.0, 4.9, "Até 60 dias", [
    "Piloto em paralelo: a pessoa digita como hoje e o pipeline roda junto",
    "Comparar divergências, medir acerto e tempo",
    "Ajustar regras com o que o piloto mostrar",
], color=TEAL, size=15)
card(s, 9.0, 1.6, 3.7, 4.9, "Até 90 dias", [
    "Produção com revisão só de exceções",
    "Diff entre tabelas e alerta de virada de promoção",
    "Painel: acerto, % de exceções, tempo por tabela",
], color=ORANGE, size=15)
text(s, 0.6, 6.7, 12.1, 0.5, "Os prazos são uma proposta para discutir com o gestor, não um compromisso fechado.", size=13, color=GRAY)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print("salvo:", os.path.abspath(OUT), len(prs.slides), "slides")
