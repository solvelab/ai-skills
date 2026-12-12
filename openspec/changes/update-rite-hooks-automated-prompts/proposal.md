# Change: Hooks do rito ignoram prompts escritos pelo Claude Code

## Why

`backlog-rite.py` e `verify-rite.py` leem cada prompt e injetam um lembrete quando ele parece pedir código ou apontar um
chute. O Claude Code entrega avisos de tarefa em segundo plano e relatórios de subagente também como prompt (issue #280).

No histórico local desta máquina, medido em 2026-12-12, o `backlog-rite.py` disparou em 171 de 1.782 avisos de tarefa e
em 1.376 de 1.441 mensagens de subagente ou de outra sessão. Ninguém pediu nada nos avisos e nos relatórios, e cada
disparo gasta contexto e empurra o modelo para um rito que não se aplica.

## What Changes

- Os dois hooks ficam em silêncio quando o prompt começa com aviso de tarefa ou relatório de subagente.
- Os selftests ganham os casos, com o formato real dessas mensagens.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: entra o requisito "Rite reminders ignore prompts the harness wrote".

## Impact

- Skills afetadas: nenhuma. Mudam dois hooks em `claude/global/hooks/`.
- Vale para quem já ligou os hooks assim que o clone local for atualizado, sem mexer em configuração.
