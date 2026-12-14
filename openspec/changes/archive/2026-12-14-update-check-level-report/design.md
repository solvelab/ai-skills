## Context

Lido em 2026-12-14 no commit `dcf82c2` da `master` (3.21.0). Seis pull requests foram feitos com os níveis (#357, #362, #365, #367, #368 e
#371). Os relatórios de cinco deles nomeiam os itens aplicados; o de #357 diz só o número de achados.

## Goals / Non-Goals

**Goals:** um relatório que nomeia os itens aplicados diz o mesmo nome que a lista; o registro de tempo é refazível por quem tem o histórico.

**Non-Goals:** novos níveis, mudar o que é sempre `full`, coleta automática de tempos, renomear os itens da lista do `bug-hunter`.

## Decisions

- **D1 — A casa da definição é o `bug-hunter`, *Depth by check level*.** É o lugar que já diz quais itens cada nível usa. Um título é o início em
  negrito do item da lista *Universal checklist*, escrito por inteiro. A tabela passa a usar esses títulos. As outras três casas (a linha do plano
  em `execution-flow.md`, a matriz em `validation-matrix.md` e o passo 14 do `SKILL.md`) só dizem "pelo título" e apontam para ela.
- **D2 — Os títulos da lista não mudam.** Renomear os onze itens para formas curtas quebraria o nome em tudo o que já os cita, e a forma inteira já é
  a única. O custo é uma tabela mais larga.
- **D3 — O script de tempo é publicado.** O requisito "A published cost claim carries re-runnable backing" vale para uma afirmação de custo que o
  catálogo publica. O registro não afirma ganho, mas traz tempos e um método; sem o script a medição de #352 já ficou fora do repositório e não
  se pode refazer. Segue o idioma de `research/execution-routing/measure.py`, com `--selftest`, e imprime só números.
- **D4 — O histórico de outros projetos entra só como contagem.** O repositório é público: nenhum nome, caminho, título ou prompt.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Quais itens da lista cada nível usa, e como se nomeia um item | `bug-hunter` (*Depth by check level*) | já é a casa; ganha a definição de título |
| Níveis de verificação e o que o relatório diz | `execute-backlog` (`validation-matrix.md`, *Check level*) | já é a casa; só diz "pelo título" e aponta para o `bug-hunter` |

## Risks / Trade-offs

- [A tabela larga some em telas pequenas] → aceito; a forma curta já enganava mais que a larga.
- [O script lê transcrições privadas] → imprime só minutos e contagens; nunca texto, caminhos ou nomes.
- [O `--selftest` do script novo não roda no pipeline sem uma linha em `ci.yml`] → fora desta lista de arquivos; reportado.
