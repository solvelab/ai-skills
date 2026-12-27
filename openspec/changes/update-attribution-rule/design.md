## Context

Lido em `bcd3ad39` (topo de `origin/master`) em 2026-12-27.

- `claude/global/personal-rules.md`, *Commits & Pull Requests*, e `skills/conventional-commit/SKILL.md`, *Hard rules*: a
  regra, limitada a commit e pull request.
- `claude/global/hooks/board-rite.py`: precedente de hook que nega em `PreToolUse` com motivo, dispensa por variável e selftest.
- A chave `attribution` das configurações cobre só commit e pull request.

## Goals / Non-Goals

**Goals:**

- O comando que publicaria a assinatura é recusado, e a recusa mostra a linha e de onde ela veio.
- Uma máquina nova é configurada de modo que a ferramenta não peça a assinatura.

**Non-Goals:**

- Reescrever o que já foi publicado.
- Esconder o uso de IA de projeto que exige a declaração.

## Decisions

- **D1 — Nega no comando que publica, não ao escrever o arquivo.** O arquivo pode ser documentação sobre a regra; o ato de
  publicar é o que a quebra.
- **D2 — Procura linhas, não palavras.** A assinatura vale no começo de uma linha ou de um argumento entre aspas. "docs: como usar
  o Claude Code" passa, e uma citação entre crases também.
- **D3 — Segue o arquivo da mensagem e o script.** Um modelo dentro de script repete a assinatura sem que ninguém a leia; olhar só
  o comando deixaria passar `bash ship.sh`.
- **D4 — Arquivo de texto ilegível avisa; script ilegível fica mudo.** No replay do histórico, o aviso para script aparecia em
  comandos que nada publicavam.
- **D5 — A dispensa vale para um comando e só depois do sim da pessoa.** É a saída para o projeto que exige a declaração.
- **D6 — Só biblioteca padrão, sem rede e sem gravar nada.**

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Sem assinatura de IA | `conventional-commit` (*Hard rules*) | already canonical; `personal-rules.md` e `OPERATIONS.md` apontam |
| Regra que precisa de gate vira hook | `agent-delegation` | link; nada restated |
| Nomes em inglês na camada de máquina | `code-locale` | link |

## Risks / Trade-offs

- Comando que busca ou remove a assinatura pode ser negado → `--grep=` e `grep` não contam, e a dispensa vale para um comando.
- Sensação de cobertura total → o docstring lista o que escapa: texto montado na execução, commit já feito, formulário no
  navegador, ferramenta MCP e sessão sem o hook.
