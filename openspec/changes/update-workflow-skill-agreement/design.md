## Context

Lido em 2026-12-22 no commit `7b9966f`. Os nove achados estão em `research/opus-5-6-audit/findings.json` (W1 a W9) e as 43 paradas em
`research/opus-5-6-audit/stops.json`: 40 deliberadas e três perguntas a mais. As 43 citações foram achadas na linha anotada (43/43).

As duas escolhas em aberto foram decididas pelo mantenedor num comentário da #414, em 2026-12-22: o `backlog` edita só a issue nomeada,
com prévia aprovada; um termo fora do Glossary sempre para o `execute-backlog`, e fora dele o motivo em linha basta.

## Goals / Non-Goals

**Goals:** em cada passo do fluxo vale uma regra, e ela pode ser cumprida; as três perguntas a mais entram em perguntas que já existem.

**Non-Goals:** tirar uma aprovação; mudar scripts ou hooks; reescrever a skill `openspec` (vanilla), cuja tabela não diz o arquivamento
em relação ao merge; os outros achados da auditoria (#408).

## Decisions

- **D1 — "Nomear" é escolher a issue a mudar.** Vale o número ou a URL no pedido de refino, ou a escolha dela na pergunta de duplicata.
  Citar uma issue como contexto ("como a #12") não vale. É o limite que deixa a regra "nunca editar o que já existia" de pé para o resto.
- **D2 — O refino mexe no texto e nos campos vazios do card, nunca na coluna.** A coluna é do `execute-backlog`. Caixas marcadas,
  comentários e o idioma da issue ficam. A issue é relida logo antes de gravar; mudou, nova prévia.
- **D3 — "Refine first" encerra a execução e ela recomeça no passo 1.** O texto mudou, então o portão roda de novo. O card não andou.
- **D4 — Uma mensagem, uma pergunta por portão.** Os três portões do passo 3 ficam escritos como hoje, cada um com as suas respostas; só
  a entrega muda. Resposta a um não vale para outro; o que ficou sem resposta é perguntado de novo, sozinho; "parar" em qualquer um para.
- **D5 — A caixa desmentida e o critério reescrito são lacunas que esperam uma decisão.** É um dos quatro motivos já aceitos no portão
  antes do pull request; não nasce uma categoria nova. A caixa fica como a pessoa deixou até a resposta. O que a execução ainda consegue
  resolver volta para a implementação antes, como qualquer critério.
- **D6 — O termo aprovado na parada entra no Glossary do plano**, e só então o `locale-ok` é escrito, porque o detector pede. O motivo em
  linha registra a decisão; não a toma.
- **D7 — A oferta de corrigir o quadro mora no relatório (passo 11).** O assistente mostra a primeira linha do `check-board.py`. A
  checagem do passo 2 não roda de novo na mesma execução.
- **D8 — O tipo segue a mesma regra das opções.** O template manda perguntar quando nenhum tipo serve; é o mesmo defeito do W5 na mesma
  prévia, e fica vazio com aviso.
- **D9 — A tarefa V.4 fica aberta no pull request da implementação.** O passo 15 já arquiva depois do merge; a varredura do passo 12
  passa a dizer que essa linha não é lacuna. Sem isso o texto do grupo de fechamento puxaria o arquivamento para antes.
- **D11 — Uma resposta "abre o pull request" vale para todas as lacunas comuns.** Só a caixa desmentida e o critério reescrito pedem
  resposta própria, porque oferecem outra escolha. Exigir uma resposta por lacuna criaria paradas em vez de juntar (revisão adversarial).
- **D12 — O arquivamento espera também as outras tarefas.** O texto antigo da V.4 dizia "after all groups above are `[x]`"; o CLI arquiva
  com tarefa aberta e só avisa, então a condição fica escrita.
- **D13 — A receita do refino são dois blocos.** O texto de antes da prévia nunca é lido de novo depois da aprovação: num bloco só, a
  comparação daria sempre igual e apagaria uma edição feita durante a prévia (revisão adversarial, reproduzido com `gh` falso).
- **D10 — Sem script novo.** A comparação das 43 paradas é evidência desta change, não uma checagem do CI.
  `lean: comparação à mão -> script quando outra change mexer nas paradas`.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Quando uma issue que já existia pode ser editada | `backlog` | canônica aqui; `execute-backlog` aponta |
| Portão do passo 3 e portão antes do pull request | `execute-backlog` | already canonical |
| Termo fora do Glossary durante a execução | `execute-backlog` (regra 8) | already canonical; `code-locale` resume em uma linha e aponta |
| O que é termo mantido e o motivo em linha | `code-locale` | already canonical |
| O que o hook de idioma faz em cada evento | `code-locale` | already canonical; `docs/en/OPERATIONS.md` perde o "the event it has today" |
| Quando a change é arquivada | `execute-backlog` (`references/spec-rite.md`) | already canonical; `openspec-drivezone`, schema e template apontam |
| Forma do comando de commit | `conventional-commit` | already canonical; o lote é `agent-delegation` |

## Risks / Trade-offs

- [Um portão some ao juntar textos] → comparação das 43 paradas antes e depois, leitura do diff inteiro do `execute-backlog` e a simulação
  com lacuna, bloqueio e responsável juntos.
- [A pessoa responde uma das três perguntas e o modelo toma como "ok" geral] → D4; a simulação responde só parte.
- [O `backlog` edita a issue errada] → D1, a prévia com o número e a releitura antes de gravar.
- [O template do `skills-rite` muda e o gate de evidência compara o texto] → `validate-rite.sh` e os selftests rodam no fim.
- [Repositórios DriveZone têm template próprio, que não está nesta máquina] → a skill diz a ordem; o template deles não muda aqui.

## Open questions

- O template `tasks.md` dos repositórios DriveZone ainda pode trazer o arquivamento no grupo de fechamento sem dizer "depois do merge". Não
  foi lido: os repositórios não estão nesta máquina.
