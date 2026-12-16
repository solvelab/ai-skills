# Change: O execute-backlog atribui o item a quem executa e informa cada papel

## Why

Ninguém aparece como responsável por um item em execução: a coluna Assignees do quadro fica vazia da criação ao merge. Medido em
2026-12-16 neste repositório: as últimas 20 issues e os últimos 10 PRs mergeados não têm assignee nem revisão, embora toda view do
padrão mostre a coluna Assignees (`skills/backlog/references/board-standard.json`). Num quadro com várias pessoas, um item em
andamento não diz quem o pegou, e duas sessões podem pegar o mesmo item sem perceber (#394).

## What Changes

- `execute-backlog`, passo 3: uma issue atribuída a outra pessoa para a execução no portão, com o card onde está, e pergunta: assumir,
  trabalhar junto ou parar. Atribuída a quem executa não para.
- `execute-backlog`, passo 8: junto com a ida para In progress, a issue é atribuída à conta do `gh` (`gh issue edit <n> --add-assignee "@me"`).
  Falha de permissão é informada e a execução segue.
- `execute-backlog`, passo 13: o PR abre com `--assignee "@me"`. Revisores só vêm do `CODEOWNERS`, pelo próprio GitHub.
- `execute-backlog`, passos 14 e 15: uma linha de papéis lida do GitHub (criado por, atribuído a, PR por, revisores pedidos ou "none"),
  no comentário da issue e no relatório; depois do merge, a conferência acrescenta quem fez o merge.
- Execução que para de vez antes do PR mantém a atribuição e diz o comando que a remove.
- `backlog`: a prévia mostra o assignee vazio com o motivo, e a criação só passa `--assignee` quando a config ou a pessoa nomeia alguém.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: novo requisito "An execution assigns its item and names every role".

## Impact

- Skill `execute-backlog`: `SKILL.md` (passos 3, 8, 13, 14, 15 e versão) e `references/board-sync.md`.
- Skill `backlog`: `SKILL.md` (passos 9 e 10 e versão), `references/issue-template.md` (*Field guidance*) e `references/gh-projects.md`
  (opção `--assignee` na criação), mais as cópias geradas por `generate.sh`.
- Nenhuma skill entra, sai ou muda de nome.
