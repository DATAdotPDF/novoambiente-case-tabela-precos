"""Testes da camada de validação. Rodar: python src/test_rules.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import rules  # noqa: E402


def idx(rows):
    return {(r.codigo, r.variacao): r for r in rows}


def main():
    rows = rules.run()
    d = idx(rows)

    # contagem: 15 estofados x 5 variações - 1 (CAM-01 grade 4 indisponível) = 74 + extras
    estof = [r for r in rows if r.variacao in rules.GRADES and r.codigo not in ("JUC-01",)]
    assert len(estof) == 74, len(estof)
    assert len(rows) == 103, len(rows)

    # 1) preço digitado errado é pego, NÃO é "corrigido" sozinho, e sai com sugestão
    r = d[("JAT-02", "Grade 2")]
    assert r.status == rules.REVISAR and r.preco is None and r.preco_sugerido == 13890.0

    # 2) errata sobrepõe o valor impresso
    r = d[("CAM-01", "Couro")]
    assert r.preco == 7940.0 and r.status == rules.CORRIGIDO and r.preco_impresso == "7.490,00"

    # 3) linha com dois valores vira promoção + regular
    assert d[("ALE-65", "Freijó (promoção)")].preco == 1390.0
    assert d[("ALE-65", "Freijó (regular)")].preco == 1650.0

    # 4) "sob consulta" não vira zero nem é inventado
    assert d[("IPE-01", "Couro")].preco is None and d[("ARD-160", "Laca colorida")].preco is None

    # 5) traço = indisponível, não gera linha
    assert ("CAM-01", "Grade 4") not in d and ("JUC-01", "Grade 4") not in d

    # 6) valor sem centavos é sinalizado
    assert d[("QUA-45", "Travertino")].status == rules.REVISAR

    # 7) nenhuma linha OK com preço vazio; nenhuma com preço <= 0
    assert all(r.preco is not None for r in rows if r.status == rules.OK)
    assert all(r.preco > 0 for r in rows if r.preco is not None)

    # 8) depois de tratada a exceção, a ordem das grades vale em todos os demais estofados
    from collections import defaultdict
    g = defaultdict(list)
    for r in rows:
        if r.variacao in rules.GRADES and r.preco is not None:
            g[r.codigo].append((rules.GRADES.index(r.variacao), r.preco))
    for codigo, v in g.items():
        v.sort()
        assert [p for _, p in v] == sorted(p for _, p in v), codigo

    print("todos os testes passaram:", len(rows), "linhas")


if __name__ == "__main__":
    main()
