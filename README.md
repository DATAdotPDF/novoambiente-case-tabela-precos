# Case prático: tabela de preços em PDF → planilha conferida

Solução para o case do processo seletivo de **Analista de IA e Automação de Processos (Novo Ambiente)**.
Entrada: PDF de exemplo (tabela de preços nº 27, fornecedor fictício). Saída: planilha estruturada
(produto, variação, preço) + lista de itens para revisão humana.

## Ideia central
**A IA propõe, o código verifica, a pessoa decide o que for duvidoso.**
Nenhum preço duvidoso entra na planilha como se fosse certo: vira status `REVISAR`, com o valor
impresso no PDF guardado ao lado.

## Pipeline
1. **Extração** (`src/extracted_raw.py`): dados lidos do PDF *como estão impressos*, sem correção.
   Neste case a leitura/estruturação do PDF foi feita por um modelo de linguagem sobre a camada de
   texto do arquivo; a transcrição está versionada para ser auditada contra o PDF.
2. **Normalização e validação** (`src/rules.py`): conversão de moeda, errata da p.4, promoção,
   "sob consulta", indisponível ("—"), ordem das grades (Grade 1 ≤ 2 ≤ 3 ≤ 4 ≤ Couro).
3. **Revisão humana**: aba "Revisão humana" da planilha, por prioridade, com coluna de decisão.
4. **Saída** (`src/build_xlsx.py`): planilha com abas Preços, Revisão humana, Condições comerciais, Conferência.

## O que o protótipo encontrou no PDF
| Item | Tratamento |
|---|---|
| JAT-02 Grade 2 impresso `1.389,00` | quebra a ordem das grades; preço em branco + sugestão `13.890,00` para confirmar |
| CAM-01 couro impresso `7.490,00` | errata da p.4 → `7.940,00` (valor impresso mantido) |
| ALE-65 Freijó* com dois valores | promoção `1.390,00` até 31/01/2027; regular `1.650,00` depois |
| QUA-45 Travertino `2.350` sem centavos | `REVISAR`; sai de linha em 31/03/2027 |
| IPE-01 couro, ARD-160 laca "sob consulta" | preço vazio, status `SOB CONSULTA` |
| CAM-01 e JUC-01 Grade 4 com traço | indisponível, sem linha |
| Lançamentos (p.5) em outro layout | JUC-01 e CAL-01 tratados |

Resultado: 103 linhas de preço, 96 OK, 7 com tratamento especial, nenhum preço inventado.

## Como rodar
```
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt   # Windows
python src/test_rules.py      # testes da validação
python src/build_xlsx.py      # gera output/tabela_precos_27_estruturada.xlsx
python src/build_deck.py      # gera output/Case_Novo_Ambiente_Pedro_Ferreira.pptx
```

## Limites (transparência)
- A extração automática de PDFs reais com layouts variados (e escaneados) não está implementada aqui;
  o desenho prevê texto do PDF + OCR + IA para estruturar, sempre seguido da validação por código.
- As sugestões de correção (ex.: `13.890,00`) nunca são aplicadas sozinhas.
- Não há números de baseline (tempo, taxa de erro): eles dependem do discovery descrito no deck.
