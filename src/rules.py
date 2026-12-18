"""Camada 2: normalização + validação determinística.

Princípio: a IA propõe, o código verifica, o humano decide o que for duvidoso.
Nada duvidoso entra na planilha final como se fosse certo: vira status REVISAR com o
valor impresso preservado ao lado.
"""
from dataclasses import dataclass, field
from typing import Optional
import re

from extracted_raw import RAW, GRADES

# Status possíveis
OK = "OK"
CORRIGIDO = "CORRIGIDO (errata)"
PROMO = "PROMOÇÃO"
REGULAR = "REGULAR (pós-promoção)"
REVISAR = "REVISAR"
SOB_CONSULTA = "SOB CONSULTA"

PRICE_RE = re.compile(r"^\d{1,3}(\.\d{3})*,\d{2}$")


@dataclass
class Row:
    codigo: str
    produto: str
    configuracao: str
    medidas: str
    variacao: str
    preco: Optional[float]
    status: str
    observacao: str
    preco_impresso: str
    pagina: int
    flags: list = field(default_factory=list)
    preco_sugerido: Optional[float] = None


def parse_brl(txt: str) -> Optional[float]:
    """'12.950,00' -> 12950.0. Aceita '2.350' (sem centavos) e devolve 2350.0."""
    t = txt.strip().replace("R$", "").strip()
    if PRICE_RE.match(t):
        return float(t.replace(".", "").replace(",", "."))
    if re.match(r"^\d{1,3}(\.\d{3})+$", t):  # sem centavos
        return float(t.replace(".", ""))
    return None


# Correções da página 4 ("valem sobre os valores impressos"), aplicadas por (código, variação).
ERRATA_PRICE = {
    ("CAM-01", "Couro"): (7940.00, "Errata p.4: valor impresso na p.2 (7.490,00) está errado; vale 7.940,00."),
}
ERRATA_NOTE = {
    ("QUA-45", "Travertino"): "Errata p.4: sai de linha em 31/03/2027; pedidos aceitos até essa data.",
}


def normalize():
    rows = []
    for codigo, produto, config, medidas, variacao, impresso, pag in RAW:
        key = (codigo, variacao)
        t = impresso.strip()

        # indisponível (não é erro): não gera linha de preço
        if t in ("—", "-"):
            continue

        # linha com dois valores (preço regular e promocional)
        if "|" in t:
            a, b = [parse_brl(x) for x in t.split("|")]
            promo, regular = min(a, b), max(a, b)
            rows.append(Row(codigo, produto, config, medidas, variacao.replace("*", "") + " (promoção)", promo,
                            PROMO, "Nota *: promoção válida para pedidos até 31/01/2027.", impresso, pag))
            rows.append(Row(codigo, produto, config, medidas, variacao.replace("*", "") + " (regular)", regular,
                            REGULAR, "Errata p.4: depois de 31/01/2027 volta a valer R$ 1.650,00.", impresso, pag))
            continue

        if t.lower() == "sob consulta":
            rows.append(Row(codigo, produto, config, medidas, variacao, None, SOB_CONSULTA,
                            "Sem preço na tabela: consultar o fornecedor.", impresso, pag))
            continue

        preco = parse_brl(t)
        status, obs, flags = OK, "", []
        if preco is None:
            status, obs = REVISAR, f"Não consegui interpretar o valor impresso: {impresso!r}."
        elif not PRICE_RE.match(t):
            status = REVISAR
            obs = "Valor impresso sem centavos (possível corte na extração). Confirmar no PDF original."
            flags.append("sem_centavos")

        if key in ERRATA_PRICE:
            novo, nota = ERRATA_PRICE[key]
            preco, status, obs = novo, CORRIGIDO, nota
        if key in ERRATA_NOTE:
            obs = (obs + " " if obs else "") + ERRATA_NOTE[key]

        rows.append(Row(codigo, produto, config, medidas, variacao, preco, status, obs, impresso, pag, flags))
    return rows


def brl(v):
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _sorted(vals):
    return all(a <= b for a, b in zip(vals, vals[1:]))


def check_grade_monotonicity(rows):
    """Em estofados a ordem Grade 1 <= 2 <= 3 <= 4 <= Couro vale em cada configuração.
    Se a ordem quebra, procura o elemento cuja remoção a restaura. Havendo mais de um candidato,
    prefere o que tem correção plausível (dígito perdido: x10 cabe entre os vizinhos).
    A SUGESTÃO nunca é aplicada sozinha: o preço final fica em branco até confirmação humana."""
    by_item = {}
    for r in rows:
        if r.variacao in GRADES and r.preco is not None:
            by_item.setdefault(r.codigo, []).append(r)
    alerts = []
    for codigo, seq in by_item.items():
        seq.sort(key=lambda r: GRADES.index(r.variacao))
        vals = [r.preco for r in seq]
        if _sorted(vals):
            continue
        cands = [i for i in range(len(seq)) if _sorted(vals[:i] + vals[i + 1:])]
        best, sug = None, None
        for i in cands:
            lo = vals[i - 1] if i > 0 else None
            hi = vals[i + 1] if i < len(vals) - 1 else None
            for mult in (10, 100):
                c = vals[i] * mult
                if (lo is None or c >= lo) and (hi is None or c <= hi):
                    best, sug = i, c
                    break
            if best is not None:
                break
        if best is None:
            best = cands[0] if cands else 0
        r = seq[best]
        prev = vals[best - 1] if best > 0 else None
        r.status = REVISAR
        r.flags.append("quebra_ordem_grade")
        r.preco_sugerido = sug
        r.observacao = (
            f"Impresso {r.preco_impresso}: quebra a ordem das grades"
            + (f" (grade anterior: {brl(prev)})" if prev else "")
            + (f". Provável dígito perdido; sugestão: {brl(sug)}" if sug else "")
            + ". Preço final em branco até confirmação."
        )
        r.preco = None
        alerts.append(r)
    return alerts


def run():
    rows = normalize()
    check_grade_monotonicity(rows)
    return rows


if __name__ == "__main__":
    rs = run()
    from collections import Counter
    print(len(rs), "linhas")
    print(Counter(r.status for r in rs))
