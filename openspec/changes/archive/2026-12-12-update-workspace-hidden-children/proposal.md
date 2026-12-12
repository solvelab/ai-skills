# Change: Diretório oculto não é repositório filho de um workspace

## Why

Os hooks do rito contam um clone em diretório oculto, como o `~/.oh-my-zsh`, como repositório filho do workspace (issue
#265). Numa sessão aberta em `~`, o primeiro arquivo em português dentro dele barra o fim do turno e manda renomear algo
que a sessão não tocou. O dono decidiu em 2026-10-05 que os hooks ignoram diretórios ocultos.

## What Changes

- `child_repos` pula nomes que começam com `.`, com o mesmo corpo nos dois hooks.
- A skill `backlog` usa a mesma definição de workspace.
- Um repositório oculto aberto como diretório de trabalho continua medido.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: os requisitos do lembrete do rito e do Stop gate passam a falar de subdiretórios visíveis.

## Impact

- Skills afetadas: `backlog` (patch). Composição do catálogo inalterada.
