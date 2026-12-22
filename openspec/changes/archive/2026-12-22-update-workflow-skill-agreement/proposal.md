# Change: As skills do fluxo de backlog dizem uma coisa só em cada passo

## Why

A auditoria do catálogo no Opus 5.6 (#408) achou nove pontos em que as skills do fluxo de backlog dão ordens opostas, e três perguntas
do `execute-backlog` que cabem em outra que já existe (#414). Quem segue as skills ou para sem precisar, ou recebe uma saída que não
existe: "refine first (point to `/backlog`)" leva a uma skill proibida de editar um item que já existia. As nove foram conferidas no
texto de `7b9966f` e todas valem.

## What Changes

- `backlog` passa a refinar **a issue que a pessoa nomeia**, com prévia da diferença aprovada antes de gravar; nenhuma outra issue
  anterior é editada (W1, decisão do mantenedor).
- `execute-backlog`, passo 3: lacunas, bloqueios e responsável vão numa mensagem só; cada um continua com a sua pergunta e a sua
  resposta (W2).
- Um termo fora do Glossary sempre para o `execute-backlog`; fora dessa execução, o `locale-ok` com motivo basta. As duas skills dizem
  isso (W3, decisão do mantenedor).
- Assistente de configuração do `backlog`: uma linha com o estado do quadro; a oferta de correção vem depois do item criado (W4).
- `backlog`: opção que não existe deixa o campo vazio e aparece na prévia, em vez de parar antes dela; vale também para o tipo (W5).
- `code-locale` descreve os dois momentos do hook: nega antes da escrita, informa depois (W6).
- `conventional-commit` deixa de afirmar o idioma deste repositório e aceita `git commit -F <arquivo>` (W7, W8).
- O arquivamento da change vem depois do merge em `openspec-drivezone`, no `schema.yaml` e no template `tasks.md` do `skills-rite`, e
  a varredura do `execute-backlog` não o conta como lacuna (W9).
- Caixa marcada que a execução desmentiu e critério reescrito no meio da execução entram na pergunta única antes do pull request.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: MODIFIED "Backlog item creation skill", "Backlog execution skill" e "Code locale has a canonical home"; ADDED "The
  archive of a change comes after the merge" e "The commit skill allows a message file".

## Impact

- Skills `execute-backlog`, `backlog`, `code-locale`, `conventional-commit` e `openspec-drivezone`, cada uma com `metadata.version` maior,
  mais as cópias de `generate.sh`.
- `openspec/schemas/skills-rite/schema.yaml` e `templates/tasks.md`: muda só o texto da tarefa de arquivamento.
- `docs/en/ARCHITECTURE.md`, `docs/en/SETUP.md`, `docs/en/SKILLS.md` e `docs/en/OPERATIONS.md` (os dois momentos do hook): uma ou duas
  linhas cada, para não contradizer as skills. Não há espelho em outro idioma.
- Nenhuma skill entra, sai ou muda de nome. Nenhuma aprovação sai: as 40 paradas deliberadas continuam.
