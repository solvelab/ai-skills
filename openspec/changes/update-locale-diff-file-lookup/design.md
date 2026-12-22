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
- **D2 — Conferir também as linhas de contexto.** Com a raiz em primeiro e só as linhas adicionadas, um diff com
  `--relative` passaria a ler o arquivo da raiz quando ele tem a mesma linha no mesmo número. As linhas de contexto
  separam os dois arquivos.
- **D3 — A raiz é a pasta com `.git`, sem chamar o git.** A função já usa essa marca como limite, e ela vale para
  worktree e submódulo. Sem `.git` acima, a ordem continua a de hoje.

As três variantes foram medidas com um protótipo fora do repositório:

| Caso (achados certos) | Hoje | Só seguir adiante | Raiz primeiro, sem contexto | Escolhida |
|---|---|---|---|---|
| diff comum, a subpasta confere por acaso (1) | 0 | 0 | 1 | 1 |
| `--relative`, a raiz confere por acaso (1) | 1 | 1 | 0 | 1 |
| `--relative -U0`, a raiz confere por acaso (1) | 1 | 1 | 0 | 0 |

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Idioma do identificador | `code-locale` | already canonical |

## Risks / Trade-offs

- Um diff com `--relative` e `-U0` não traz contexto. Se a raiz tiver a mesma linha no mesmo número, o arquivo lido é o
  da raiz. O caso é declarado no KNOWN LIMIT 7. As receitas publicadas não usam nenhuma das duas opções.
- A conferência fica mais exigente e poderia recusar um arquivo que hoje é aceito → a comparação com commits reais, na
  simulação, mede isso.
