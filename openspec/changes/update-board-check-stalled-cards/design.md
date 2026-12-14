## Context

Lido em 2026-12-14 no commit `89793cd`. `check-board.py` faz uma consulta ao quadro (`QUERY`) e só lê cards no `--apply`, por inteiro, para provar que
nada mudou neles. A skill lê as primeiras linhas do relatório. A Delivered dos onze quadros no padrão é igual em todos: tabela, `status:Done`,
ordem `Closed DESC`, sem agrupamento.

## Goals / Non-Goals

**Goals:** card parado e issue fechada fora de Done aparecem no relatório e na prévia; Delivered lista só o que foi concluído; os quadros no padrão são
corrigidos sem perder a ordem e sem uma segunda Delivered.

**Non-Goals:** mover, fechar ou comentar card; cobrar cards de Backlog e Ready; limite por coluna e relatórios de tempo; reescrever o README dos quadros que
já têm um; mudar campos.

## Decisions

- **D1 — Consulta separada, com filtros.** Os cards vêm numa segunda consulta, com `items(query:)`: se ela falhar, a conferência do quadro continua
  valendo e a linha diz que os cards não foram conferidos. Duas listas na mesma consulta, 100 cards cada; passou disso, o relatório diz quantos leu e
  quantos existem.
- **D2 — O filtro é conferido antes de acreditar nele.** Medido: um qualificador que o GitHub não conhece responde zero cards, sem erro
  (`stage:Done` -> 0 de 142). Zero cards parados e filtro não entendido seriam a mesma resposta. O qualificador sai do nome do campo Status da
  configuração, e a consulta também pede o total de cards e os que o filtro acha em todas as colunas: com cards no quadro e nenhum achado, a linha diz
  "não conferido". O mesmo vale para um quadro sem a coluna de andamento, de revisão ou Done: o filtro por uma coluna que não existe também responde zero.
- **D3 — O tempo é o `updatedAt` do valor de Status**, que pertence ao quadro lido. Parado é mais de `stalled_after_days` vezes 24 horas. Ele bateu
  com o último evento do histórico em 6 de 6 cards; o `createdAt` do mesmo valor era anterior nos 6 e não serve. Sem data, ou com data que não se lê, o card entra na lista com o
  tempo desconhecido, no fim.
- **D4 — Aviso, não desvio.** As listas ficam fora de `audit()`: o código de saída e o "no padrão" não mudam. `--apply` não mostra as listas, porque não
  há nada ali que ele corrija.
- **D5 — `reason:completed` na view.** Medido: deixa de fora `NOT_PLANNED` e `DUPLICATE`. Também deixa de fora rascunho e pull request em Done; hoje não há
  nenhum nos onze quadros.
- **D6 — O padrão anterior é dado (`previous_views`)**, como já são as views originais do GitHub. São três formas, as que o padrão anterior de fato
  deixa: a ordem por Closed já posta na tela; criada pelo `--apply` e ainda sem a ordem; e a "Team items" ajustada, ainda agrupada por Status. Campo
  visível a mais não conta como mudança, como já não conta na conferência.
- **D7 — A correção grava só o filtro.** `updateProjectV2View` aceita só `filter`. Mandar a lista de campos visíveis poderia tirar Type da view, porque a API
  nem devolve nem aceita Type. A leitura de volta compara nome, leiaute e filtro, e a conferência final acusa uma ordem perdida.
- **D8 — Uma view da pessoa não é tocada.** Filtro anterior com outra ordem ou outro agrupamento não casa com nenhuma forma de D6: a view fica, e a
  padrão é criada ao lado, como o requisito já manda.

Alternativas recusadas: ler todos os cards e filtrar aqui (um quadro tem mais de 600); usar o histórico da issue (uma consulta por card, e o histórico de
um dos casos não tem a mudança); tratar card parado como desvio (todo quadro sairia do padrão por trabalho normal).

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Como é o quadro padrão, o limite de dias e o padrão anterior | `backlog` (`references/board-standard.json`) | já é a casa |
| O que a conferência avisa e como desligar | `backlog` (`references/backlog-config.md`) | já é a casa |
| Limites da API do quadro | `backlog` (`references/gh-projects.md`) | não muda |
| Leitura da configuração | `execute-backlog` (`references/move-card.py`) | não muda |

## Risks / Trade-offs

- [O aviso vira ruído] -> só duas colunas, 7 dias, uma linha, e nada quando não há o que dizer.
- [Todo quadro no padrão mostra uma diferença até ser corrigido] -> a lista de quadros e comandos vai para a aprovação do mantenedor, o modelo entre os primeiros.
- [Gravar só o filtro pode mexer em algo que a API não mostra (Type, soma)] -> a entrada da mutação só leva o filtro; a prova é olhar a view na tela no
  primeiro quadro corrigido, antes dos outros.
- [O GitHub muda o `updatedAt` sem o card mudar de coluna] -> o card parece mais novo e o aviso atrasa; não foi possível provar quando isso acontece.
- [Card de pull request] -> nenhum quadro visível tem um; o comportamento de `is:open` nele não foi medido.
