## Context

Lido em 2026-12-22 sobre `69fa4f3`. A função `new_version` veio com a #267. Os caminhos de um diff são relativos à raiz
do repositório, a não ser que ele tenha sido feito com `--relative`, e o diff não diz qual dos dois casos é.

Neste repositório a colisão é comum: 48 caminhos da raiz existem também dentro de `plugins/workflow`.

## Goals / Non-Goals

**Goals:** o mesmo diff dá os mesmos achados da raiz e de qualquer subpasta, e o diff com `--relative` continua bem lido.

**Non-Goals:** as regras de nome e de prosa, os hooks de sessão e o detector de prosa, que não abre arquivo no `--diff`.

## Decisions

- **D1 — A raiz do repositório vem primeiro.** É a base dos caminhos no diff comum. Só seguir para a próxima pasta quando
  o arquivo não confere resolveria o exemplo da issue, mas não o caso em que o arquivo da subpasta confere por acaso.
- **D2 — O identificador do diff decide entre dois arquivos.** Com a raiz em primeiro, um diff com `--relative` passaria a
  ler o arquivo da raiz quando ele tem a mesma linha no mesmo número. A linha `index` do diff traz o identificador da
  versão nova, e ele só bate com o arquivo certo. Ele escolhe, não exclui: sem nenhum que bata, vale o primeiro.
- **D3 — A raiz é a pasta com `.git`, sem chamar o git.** A função já usa essa marca como limite, e ela vale para
  worktree e submódulo. Sem `.git` acima, a busca continua a de hoje: para no primeiro arquivo que existe.

- **D4 — As linhas de contexto não são condição.** O plano aprovado conferia também essas linhas, e a revisão mostrou que
  isso recusa o arquivo certo. Basta uma linha vizinha editada depois do `git add`, ou `diff.submodule=log` na
  configuração, para um identificador em português passar no pre-commit. A escolha pelo identificador substituiu a regra.

As variantes foram medidas (achados certos entre parênteses):

| Caso | Hoje | Só seguir adiante | Raiz primeiro | Raiz primeiro, com contexto | Escolhida |
|---|---|---|---|---|---|
| diff comum, a subpasta confere por acaso (1) | 0 | 0 | 1 | 1 | 1 |
| `--relative`, a raiz confere por acaso (1) | 1 | 1 | 0 | 1 | 1 |
| `--relative -U0`, a raiz confere por acaso (1) | 1 | 1 | 0 | 0 | 1 |
| linha vizinha editada depois do `git add` (1) | 1 | 1 | 1 | 0 | 1 |

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Idioma do identificador | `code-locale` | already canonical |

## Risks / Trade-offs

- O identificador não bate com arquivo nenhum quando ele foi editado depois do `git add`, passa por um filtro de conteúdo
  que não seja o de fim de linha, ou o diff não tem a linha `index`. Aí vale o primeiro que tem as linhas adicionadas, que pode ser o outro. O caso é
  declarado no KNOWN LIMIT 7. No diff comum ele já existia.
- O identificador é conferido só em SHA-1. Num repositório SHA-256 vale a ordem das pastas.
