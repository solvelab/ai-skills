## Context

Lido em 2026-12-12 no commit `83a9b90`. O evento da ferramenta `Skill` traz `session_id` e `tool_input.skill`, com o nome
completo (`ai-skills-frontend:ui-design`), medido numa sessão real do Claude Code 2.1.318. Nenhum evento lista as skills
disponíveis.

## Goals / Non-Goals

**Goals:** a skill entra no contexto quando a sessão começa a escrever uma tela.

**Non-Goals:** bloquear a escrita; ler a transcrição; servir a outras skills.

## Decisions

- **D1 — Informar, e não negar.** Saber se a mudança altera o que a pessoa vê é um julgamento; o caminho do arquivo é só um
  indício. Negar com base num indício cobraria de toda correção interna.
- **D2 — A marca é um arquivo vazio por sessão, no diretório temporário.** Criado com `O_EXCL`, garante um lembrete só,
  mesmo com duas escritas em paralelo. A transcrição não é lida, porque o formato dela não é contrato.
- **D3 — A disponibilidade vem das configurações.** `enabledPlugins`, na ordem local, projeto, usuário, e a pasta da skill
  instalada sem plugin. Distribuir o hook dentro do plugin resolveria isso sem ler nada, mas ligaria um hook em quem só
  pediu skills.
- **D4 — Um subagente conta à parte.** Ele tem contexto próprio: a skill carregada fora dele não está nele.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Qualidade visual e de texto de uma tela | `ui-design` | link: o lembrete só nomeia a skill |
| Regra que precisa disparar sem o modelo notar vira hook | `agent-delegation` | already canonical |

## Risks / Trade-offs

- Lembrete em mudança que não altera a tela → um por sessão, e o texto diz que pode seguir sem a skill.
- O aviso chega junto do resultado da primeira escrita → o texto pede para rever o que já foi escrito.
