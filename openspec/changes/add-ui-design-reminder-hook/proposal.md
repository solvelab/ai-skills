# Change: Um lembrete carrega a `ui-design` quando uma tela vai ser escrita

## Why

A `ui-design` só vale no contexto antes de a tela ser escrita. Com a descrição da v3.8.1 ela carregou em 3 de 4 pedidos que
falam em criar uma tela, e em 0 de 2 que só nomeiam a funcionalidade (issues #308 e #311).

## What Changes

- Hook novo `claude/global/hooks/ui-design-reminder.py`, em `PreToolUse`: na primeira escrita de um arquivo de tela da
  sessão, com a skill disponível e ainda não carregada, acrescenta um lembrete ao contexto. Nunca nega a escrita.
- README: ligação e limites. CI: o selftest do hook.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: requisito novo, "The UI design skill is recalled when a screen is written".

## Impact

- Skills afetadas: nenhuma. Quem não liga o hook não muda.
