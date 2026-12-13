## Context

Lido em 2026-12-13 no commit `64be03e`, com `gh 2.106.0`. Oito dos dez quadros da organização, e um de conta pessoal, têm as views originais
do GitHub, com configuração idêntica entre eles. O `code-drivers` tem uma view só, "View 1", e não tem Priority.

## Goals / Non-Goals

**Goals:** corrigir um quadro em poucos minutos, com a pessoa vendo a lista antes e sem perder card, valor ou view.

**Non-Goals:** apagar views, campos, colunas ou cards; mudar as opções de um campo que já existe; corrigir vários quadros numa execução;
ligar automações, que a API não permite.

## Decisions

- **D1 — A aprovação é um código.** `--apply` mostra a lista e um código calculado do quadro, da lista e da configuração atual. Só
  `--approve <código>` escreve, depois de refazer a lista; se algo mudou no meio, o código não serve mais e a lista nova aparece.
  Quem roda costuma ser um agente sem terminal interativo, e uma pergunta "s/n" seria respondida por ele.
- **D2 — As mudanças saem dos desvios da conferência (FR1).** Não há uma segunda leitura do padrão: o que a conferência não acusa não é tocado.
- **D3 — View original é reconhecida pela configuração inteira.** Nome, layout, filtro, campos visíveis na ordem, ordenação e agrupamentos
  iguais aos do GitHub. Backlog e Priority board viram as de mesmo nome; "Team items" ou "View 1" vira Delivered, como foi feito na #328.
  Qualquer diferença quer dizer que alguém mexeu, e então a view nova nasce ao lado.
- **D4 — Views com o mesmo nome.** Uma view nova ao lado de uma "Backlog" alterada repete o nome. A conferência passa a julgar a mais próxima
  do padrão; sem isso, a segunda execução criaria outra.
- **D5 — Diferença só de ordem ou agrupamento vai para a tela.** A API não altera nenhum dos dois numa view que existe e pode mostrá-los
  atrasados (#328). Criar outra view por causa disso duplicaria uma que já está certa.
- **D6 — Criar usa REST, alterar usa GraphQL.** `POST /orgs/{org}/projectsV2/{n}/views` e `/users/{user_id}/projectsV2/{n}/views` aceitam
  ordenação e agrupamento; `createProjectV2View` não tem essas entradas.
- **D7 — Priority da organização primeiro.** Se a organização tem um campo de issue com o nome esperado, ele é ligado ao quadro; senão é
  criado um campo com as opções do padrão. Um quadro com um Priority próprio numa organização que já tem o dela guardaria o valor em dois lugares.
- **D8 — Cópia e comparação são do script.** A cópia traz a configuração e os valores dos cards e vai para
  `${XDG_STATE_HOME:-~/.local/state}/ai-skills/boards/`, fora do repositório. Sem conseguir salvar, nada é alterado. Depois das escritas, os
  cards são lidos de novo: card que sumiu ou valor que mudou é apontado.
- **D9 — Recusa e queda são coisas diferentes.** Uma recusa da API vira item da lista da tela, e as outras mudanças seguem. Sem resposta do
  `gh`, o script para e separa o que foi feito, o que não se sabe e o que não foi feito. Rodar de novo retoma, porque a lista é refeita.
- **D10 — Descrição e README só entram no que está vazio.** O texto proposto aparece na lista antes da aprovação.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Como é o quadro padrão | `backlog` (`references/board-standard.json`) | já canônico; ganha as views originais e as opções de Priority |
| Texto que explica o quadro | `backlog` (`references/board-readme.md`) | mora aqui, novo |
| Leitura da configuração e chamada ao `gh` | `execute-backlog` (`references/move-card.py`) | já canônico; o script importa |
| Limites da API nos quadros | `backlog` (`references/gh-projects.md`) | mora aqui; o `SKILL.md` aponta |

## Risks / Trade-offs

- O GitHub pode mudar as views originais → a view deixa de ser reconhecida e ganha uma nova ao lado; nada se perde.
- Alguém mexe num card durante a execução → a comparação aponta a diferença, e o relatório diz que pode ter sido outra pessoa.
- A cópia serve para consulta e para refazer à mão; não há comando de desfazer.

## Open Questions

A medir no quadro de teste, antes de escrever a regra correspondente:

- O GitHub aceita duas views com o mesmo nome?
- A criação por REST aceita Closed entre os campos visíveis? Na #328 ela recusou Closed na ordenação.
- `createProjectV2IssueField` liga o campo Priority da organização a um quadro que não tem um?
- A criação de view por REST funciona numa conta pessoal? Só a leitura foi conferida; escrever num quadro pessoal pede outro quadro de teste.
