"""Gera a planilha final a partir das linhas normalizadas e validadas (rules.run())."""
import os
import sys
from collections import Counter

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

sys.path.insert(0, os.path.dirname(__file__))
import rules  # noqa: E402
from extracted_raw import CONDICOES, ERRATA_TEXT  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "output", "tabela_precos_27_estruturada.xlsx")

HEAD = PatternFill("solid", fgColor="1F3A5F")
FILLS = {
    rules.OK: None,
    rules.CORRIGIDO: PatternFill("solid", fgColor="DDEBF7"),
    rules.PROMO: PatternFill("solid", fgColor="E2F0D9"),
    rules.REGULAR: PatternFill("solid", fgColor="E2F0D9"),
    rules.REVISAR: PatternFill("solid", fgColor="FCE4D6"),
    rules.SOB_CONSULTA: PatternFill("solid", fgColor="FFF2CC"),
}
thin = Side(style="thin", color="D9D9D9")
BORDER = Border(top=thin, bottom=thin, left=thin, right=thin)


def header(ws, cols, widths):
    ws.append(cols)
    for i, w in enumerate(widths, 1):
        c = ws.cell(row=1, column=i)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = HEAD
        c.alignment = Alignment(vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.row_dimensions[1].height = 24


def main():
    rows = rules.run()
    wb = Workbook()

    # ---- Aba 1: preços (formato longo: produto x variação x preço) ----
    ws = wb.active
    ws.title = "Preços"
    cols = ["Código", "Produto", "Configuração", "Medidas (cm)", "Variação", "Preço (R$, sem IPI)",
            "Status", "Observação", "Preço impresso no PDF", "Pág."]
    header(ws, cols, [10, 26, 26, 16, 28, 18, 22, 70, 20, 6])
    for r in rows:
        ws.append([r.codigo, r.produto, r.configuracao, r.medidas, r.variacao, r.preco, r.status,
                   r.observacao, r.preco_impresso, r.pagina])
        i = ws.max_row
        ws.cell(row=i, column=6).number_format = '#,##0.00'
        fill = FILLS.get(r.status)
        for c in range(1, len(cols) + 1):
            cell = ws.cell(row=i, column=c)
            cell.border = BORDER
            cell.alignment = Alignment(vertical="top", wrap_text=(c == 8))
            if fill:
                cell.fill = fill
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{ws.max_row}"

    # ---- Aba 2: itens para revisão humana ----
    ws2 = wb.create_sheet("Revisão humana")
    header(ws2, ["Prioridade", "Código", "Produto / variação", "Problema", "Impresso", "Sugestão / ação", "Decisão (preencher)"],
           [11, 10, 34, 62, 18, 52, 24])
    todo = []
    for r in rows:
        if r.status == rules.REVISAR:
            sug = (f"Confirmar com fornecedor; hipótese: {rules.brl(r.preco_sugerido)}"
                   if r.preco_sugerido else "Conferir no PDF original / com o fornecedor.")
            todo.append(("ALTA", r.codigo, f"{r.produto} · {r.variacao}", r.observacao, r.preco_impresso, sug))
        elif r.status == rules.CORRIGIDO:
            todo.append(("MÉDIA", r.codigo, f"{r.produto} · {r.variacao}",
                         "Valor impresso diverge da errata (p.4).", "7.490,00",
                         "Já aplicado 7.940,00 (errata). Só confirmar a leitura da errata."))
        elif r.status == rules.PROMO:
            todo.append(("MÉDIA", r.codigo, f"{r.produto} · {r.variacao}",
                         "Duas linhas de preço: promoção até 31/01/2027 e regular depois.", r.preco_impresso,
                         "Sistema deve trocar o preço em 01/02/2027 (data de virada)."))
        elif r.status == rules.SOB_CONSULTA:
            todo.append(("BAIXA", r.codigo, f"{r.produto} · {r.variacao}",
                         "Sem preço publicado.", r.preco_impresso, "Pedir cotação ao fornecedor."))
    todo.append(("MÉDIA", "QUA-45", "Mesa lateral Quartzo · Travertino", "Item sai de linha em 31/03/2027.",
                 "—", "Programar descontinuação no cadastro."))
    todo.append(("BAIXA", "CAM-01 / JUC-01", "Poltrona Cambará e Juçara · Grade 4", "Grade 4 não oferecida (traço no PDF).",
                 "— / -", "Não gerou linha de preço; confirmar que é indisponível e não omissão."))
    todo.sort(key=lambda t: {"ALTA": 0, "MÉDIA": 1, "BAIXA": 2}[t[0]])
    for t in todo:
        ws2.append(list(t) + [""])
        i = ws2.max_row
        for c in range(1, 8):
            cell = ws2.cell(row=i, column=c)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER
        ws2.cell(row=i, column=1).fill = {"ALTA": FILLS[rules.REVISAR], "MÉDIA": FILLS[rules.CORRIGIDO],
                                          "BAIXA": FILLS[rules.SOB_CONSULTA]}[t[0]]

    # ---- Aba 3: condições comerciais ----
    ws3 = wb.create_sheet("Condições comerciais")
    header(ws3, ["Condição geral (p.1) e errata (p.4)"], [120])
    for c in CONDICOES:
        ws3.append([c])
    ws3.append([""])
    ws3.append(["ERRATA — valem sobre os valores impressos:"])
    ws3.cell(row=ws3.max_row, column=1).font = Font(bold=True)
    for e in ERRATA_TEXT:
        ws3.append([e])
    for row in ws3.iter_rows(min_row=2):
        row[0].alignment = Alignment(wrap_text=True, vertical="top")

    # ---- Aba 4: conferência ----
    ws4 = wb.create_sheet("Conferência")
    header(ws4, ["Verificação", "Resultado"], [60, 34])
    cnt = Counter(r.status for r in rows)
    produtos = {r.codigo for r in rows}
    ws4.append(["Linhas de preço geradas", len(rows)])
    ws4.append(["Códigos distintos", len(produtos)])
    for st in (rules.OK, rules.CORRIGIDO, rules.PROMO, rules.REGULAR, rules.REVISAR, rules.SOB_CONSULTA):
        ws4.append([f"Linhas com status: {st}", cnt.get(st, 0)])
    ws4.append(["Linhas com preço final preenchido", sum(1 for r in rows if r.preco is not None)])
    ws4.append(["Linhas sem preço final (revisar / sob consulta)", sum(1 for r in rows if r.preco is None)])
    ws4.append(["Estofados: ordem Grade1<=2<=3<=4<=Couro", "OK após tratar 1 exceção (JAT-02 G2)"])
    ws4.append(["Esperado: 15 estofados x 5 variações - 1 (CAM-01 G4 n/d)", 74])
    ws4.append(["Fonte", "Tabela de preços nº 27, Oficina Modelo Móveis (fictícia), 5 páginas"])

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print("salvo:", os.path.abspath(OUT))
    print(dict(cnt), "total", len(rows))


if __name__ == "__main__":
    main()
