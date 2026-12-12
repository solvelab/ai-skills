# Change: O Stop gate e a status line deixam de travar o índice do git

## Why

O `git diff HEAD` do Stop gate reescreve o `.git/index` do repositório medido quando dois ou mais arquivos estão com stat
sujo (issue #266). Se o prazo estoura, o hook mata o git com SIGKILL e o `.git/index.lock` fica órfão: bloqueou um
`git switch` por 43 minutos. Um comentário da issue relata o mesmo lock no meio de um turno, quando o Stop gate não roda.
A status line publicada no catálogo roda `git status`, que também trava o índice, e o Claude Code cancela a status line
que ainda está rodando quando chega outra atualização.

## What Changes

- O Stop gate mede com `diff.autoRefreshIndex=false`: o `git diff` não grava o índice nem cria o lock.
- A status line roda `git status` com `GIT_OPTIONAL_LOCKS=0`.
- O selftest do Stop gate mata o git no meio da medição e confere que o índice não mudou e que não há lock.
- O limite conhecido sai do docstring e do README.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "The code-locale rite closes the turn, not only the write" passa a proibir escrita no índice medido;
  "Tooling skills show what the tool prints today" ganha o mesmo para a status line.

## Impact

- Skills afetadas: `claude-statusline` (patch). Composição do catálogo inalterada.
- Quem copiou o `statusline.sh` precisa copiar de novo.
