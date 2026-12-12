## Context

Lido na `master` em 2026-12-12, depois do merge da #278. A correção da #278 deixou no texto das skills que os blocos
omitem imports e nomes vizinhos. O requisito vigente não admite isso, e nada conferia nenhum dos dois.

## Goals / Non-Goals

**Goals:** um exemplo TSX que usa API inexistente na versão fixada reprova o CI.

**Non-Goals:** montar componentes num navegador no CI; blocos de outras linguagens; completar os imports dentro das skills.

## Decisions

- **D1 — Completar só pela tabela.** Declarar como `any` todo nome desconhecido faria um import errado passar. Um nome fora
  da tabela reprova.
- **D2 — A tabela também é checada.** Entrada sem uso e contagem de erro diferente da esperada são achados. É o que
  impede uma exceção de ficar escondida.
- **D3 — O bloco é gravado com linhas em branco antes.** A linha do compilador é a linha do Markdown, sem conta.
- **D4 — Duas passadas do compilador.** A primeira diz quais nomes faltam, com a análise do próprio TypeScript; um
  regex erraria escopo e sombreamento.
- **D5 — Falha de medição sai com código 2.** Dependência ausente ou saída que o script não entende nunca conta como
  aprovação.
- **D6 — Dependências num diretório próprio, com lockfile e `--ignore-scripts`.** O repositório continua sem
  `package.json` na raiz, e nenhum pacote executa código ao ser instalado no CI.
- **D7 — Comparar a versão declarada na skill com a instalada.** Sem isso o CI conferiria uma versão e o texto
  afirmaria outra.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Bloco compila ou é marcado | capability `skills-authoring` | already canonical |
| Doutrina de R3F | skills `r3f-*` | nenhuma mudança |

## Risks / Trade-offs

- O passo depende do npm → versões travadas, cache por hash do lockfile e cerca de 10 s de instalação medidos.
- Nome vizinho vira `any`, e um erro atrás dele passa → a tabela lista esses nomes por arquivo e o docstring avisa.
- Um bloco pode passar no tipo e quebrar ao montar → fora do escopo, e declarado no script.
