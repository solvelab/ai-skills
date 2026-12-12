## Context

Lido no commit `4385aec` em 2026-12-12. Consumidores baixam o script pinado e o rodam na raiz do checkout no CI.

## Goals / Non-Goals

**Goals:** nenhum arquivo de texto do repositório escapa calado; o gate não vaza o que acha.

**Non-Goals:** classes novas de credencial (a de NKEY é a #268); re-pinar consumidores.

## Decisions

- **D1 — `git ls-files` decide o que ler, não o disco.** Um arquivo ignorado não vai para o repositório; um rastreado
  dentro de `node_modules` vai. Não rastreados entram porque são o próximo commit.
- **D2 — Binário é ter um byte NUL nos primeiros 8000, como o git faz.** UTF-16 com BOM é texto e é decodificado.
- **D3 — IPv4 público é detalhe operacional.** Exigir contexto de endereço seria adivinhar pela frase. Um endereço não é
  credencial, e continua na saída.
- **D4 — Nunca imprimir o valor, nem cortado.** Os primeiros caracteres já identificam o token.
- **D5 — Não conseguir ler é código 2.** Um gate que não mediu não aprova.
- **D6 — Histórico por `git cat-file --batch`.** Sem a lista de sufixos são muito mais objetos, e um processo por objeto
  não escala.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Gate de credenciais | capability `skills-authoring` | already canonical |

## Risks / Trade-offs

- Mais arquivos lidos podem trazer falso positivo → medido nas árvores do ai-skills e do mantis antes do PR.
- Credencial dentro de binário não é vista → a saída conta os binários pulados e o docstring declara.
