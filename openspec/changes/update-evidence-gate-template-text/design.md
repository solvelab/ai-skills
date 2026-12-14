## Context

Lido em 2026-12-14 no commit `89793cd` da `master`. `_shape_ok` e `_simulation_shape_ok` aceitam E.3, E.4 e S.3 por `NEGATIVE` ou
`len(body) > 120` sobre o corpo inteiro, e o corpo inclui a frase do modelo. A frase mudou antes (#361, E.4), então ela não pode ser fixada
no script.

## Goals / Non-Goals

**Goals:** E.3, E.4 e S.3 marcadas só com a frase do modelo são recusadas; respostas reais continuam passando; reescrever o modelo não
desliga a regra.

**Non-Goals:** julgar se a resposta é verdadeira; o preenchimento de mais de 120 caracteres que não nomeia nada (limite 7, #117); corrigir
changes arquivadas; reconhecer redações antigas do modelo.

## Decisions

- **D1 — A frase vem do modelo, lido em tempo de execução (TR1).** `parse_boxes` já sabe juntar as linhas de continuação; o mesmo parser lê
  `templates/tasks.md` do `root` recebido (o selftest roda sobre uma cópia, então lê a cópia). Sem cópia da frase no script.
- **D2 — O que conta é o resíduo.** Com a frase presente no corpo, ela é retirada e o resíduo precisa ter ao menos uma palavra de 2 letras ou
  mais. Não se aplica a regra antiga (`NEGATIVE` ou 120) ao resíduo: medida nos arquivados, ela recusaria 13 respostas reais curtas, em
  português ("Nada escapou na simulação.", "Não medido: Windows..."), que hoje passam só por causa da frase. Sem a frase no corpo, vale a regra
  antiga, como hoje.
- **D3 — Modelo ausente, ilegível ou sem a caixa vira achado.** Um achado `template text`, que reprova, em vez de pular. Uma regra cuja
  referência some se desliga sozinha; aqui ela grita.
- **D4 — Redação antiga não é reconhecida: declarado e visível.** Medido: a redação antiga de E.4 tem razão de similaridade 0,69 com a atual, e
  as respostas arquivadas que a usam mais um texto curto têm 0,61 a 0,69; nenhum limiar separa as duas. Em vez de um limiar que recusaria
  respostas reais, o escape entra como limite conhecido 8 e como caso do selftest sem achado, como o limite 7. Para não ficar mudo (critério 5), o relatório de densidade
  imprime, só como relatório e sem mudar o código de saída, uma linha por caixa E.3/E.4/S.3 marcada que não traz a frase atual e passou pela
  regra mais frouxa. Ruído esperado em respostas que trocam a frase por texto próprio; a contagem é medida e entra no PR.
- **D5 — Mensagem diz o que falta:** "repeats the sentence of the template and adds nothing — write the gap/follow-up/escape beyond it, or state
  there is none".

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Forma do registro de evidência (o gate) | nenhuma skill; requisito `skills-catalog` e `scripts/validate-rite-evidence.py` | já é a casa; só ganha o parágrafo |
| Frase de cada caixa | `openspec/schemas/skills-rite/templates/tasks.md` | já é a casa; o script a lê, não a copia |

## Risks / Trade-offs

- [Caixa legítima recusada] → medido nos arquivados antes de entregar; D2 evita a regra que recusaria 13.
- [Modelo reescrito com a caixa apagada ou renumerada] → D3: achado, não silêncio.
- [Redação antiga só marcada passa] → D4: declarado, medido pelo selftest e impresso no relatório.
- [Linha de relatório vira ruído] → só relatório; contagem medida.
- [Resíduo mínimo ("Checked") passa] → mesmo tipo de proxy do limite 7; a regra não julga a qualidade da resposta.
