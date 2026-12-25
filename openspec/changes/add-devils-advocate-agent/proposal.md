# Change: Um agente que questiona qualquer entrega

## Why

Cada revisor de hoje olha um lado: se o código quebra (`bug-hunter-analyst`), se um fato é verdade
(`grounding-researcher`), se uma skill segue as regras (`skill-auditor`). Nenhum faz a pergunta que vem antes: a entrega
responde ao pedido, e vale a pena? O resultado é uma entrega certa nos detalhes que erra o alvo, e quem percebe é a
pessoa que pediu (issue #451).

## What Changes

- `agents/devils-advocate.md`: agente só de leitura que recebe o pedido, a entrega e o momento (`under-way` ou `done`)
  e devolve um veredito (`holds`, `holds-with-gaps`, `does-not-hold`), até sete perguntas com evidência, as lacunas, as
  melhorias, o que se sustenta e o que não foi examinado. Uma segunda rodada diz quais perguntas ficaram resolvidas.
- `generate.sh`: o agente vai para o grupo `workflow`; as cópias e as descrições dos plugins são geradas.
- `docs/en/ARCHITECTURE.md`: a árvore de arquivos e a razão da admissão pelos três testes.
- `research/devils-advocate/`: o protocolo e o resultado da prova em entregas reais.
- `agents-catalog`: ADDED **A published agent questions a delivery against its request**; MODIFIED **Agents have a single canonical home and no
  orphans**, que mandava dar ao agente uma linha no README. Os agentes são documentados em `docs/en/ARCHITECTURE.md`.

## Deliberately not done

- Chamar o agente sozinho em alguma etapa do fluxo: é a #452, que espera a prova desta.
- Bloquear, corrigir a entrega ou repetir o trabalho dos outros três agentes.
- Checagem mecânica do contrato de saída: honrar o contrato é julgamento, e o cabeçalho de
  `scripts/validate-agents.py` já diz que não o cobre.

## Impact

- Affected specs: `agents-catalog` (ADDED e MODIFIED).
- Affected skills: nenhuma. O catálogo continua com 41 skills; um agente não conta como skill.
- Affected code: `generate.sh` (uma linha no mapa), `plugins/workflow/` e `.claude-plugin/marketplace.json` (gerados).
