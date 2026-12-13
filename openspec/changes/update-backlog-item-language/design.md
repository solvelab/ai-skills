## Context

Lido em 2026-12-13 no commit `10cbc38`. O template do `backlog` e a seção *Code Locale* das regras pessoais davam respostas
diferentes para o idioma da issue. O detector de prosa de `code-locale` já existe e mede Markdown, mas num parágrafo em outro idioma
ele só avisa: lista o trecho como `[advisory]`, mostra `findings: 0` e sai com código 0.

## Goals / Non-Goals

**Goals:** uma resposta só para o idioma do item, visível na prévia e conferida antes de criar.

**Non-Goals:** mudar o idioma de commits, PRs, documentação e comentários de código; traduzir issues fechadas; criar chave de
configuração.

## Decisions

- **D1 — A primeira fonte que responde decide:** regra do usuário, declaração do repositório, README. O idioma do chat nunca é fonte.
  Alternativa descartada: uma chave em `backlog.yml`, porque a regra do usuário já cobre todos os repositórios.
- **D2 — A prévia abre com um resumo no idioma do chat.** Quem aprova precisa entender tudo o que a aprovação cobre. Alternativa
  descartada: traduzir o corpo inteiro, que dobra o texto e cria duas versões para comparar.
- **D3 — A conferência lê os trechos avisados, e não o código de saída.** Em Markdown o detector nunca reprova. Um corpo todo em
  português sai com código 0 e 11 avisos.
- **D4 — Título, cabeçalhos e tabelas são lidos por quem escreve.** O detector pula tabelas e cabeçalhos curtos.
- **D5 — O detector não muda.** Ele avisa em Markdown de propósito, e os hooks e o CI dependem disso.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Que camada fica em que idioma, e que a regra do usuário pode fixar o das issues | `code-locale` | uma frase nova |
| De onde vem o idioma do item, prévia e conferência | `backlog` | mora aqui, com link para `code-locale` |
| Idioma do comentário na issue | `execute-backlog` | uma frase nova |
| Inglês como idioma das issues deste mantenedor | `claude/global/personal-rules.md` | regra local |

## Risks / Trade-offs

- Quem aprova pode perder um detalhe que só está no corpo em inglês → o resumo tem lista fechada do que carregar.
- O detector só conhece português e inglês → outro idioma vira aviso na prévia, e não bloqueio.
- Um item em inglês pode citar texto em português de propósito → a citação entre aspas ou crases já é ignorada pelo detector.

## Open Questions

- O caminho completo, com o item criado no GitHub, só se confirma com a próxima ideia real depois do release.
