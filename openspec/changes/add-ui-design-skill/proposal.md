# Change: Skill `ui-design`, a casa das regras de interface

## Why

O catálogo não tem regra para a qualidade visual e de texto de uma tela (issue #269). O primeiro painel do
`solvelab/decision-hub` funcionava, passava nos testes e foi rejeitado pelo dono, que não programa: "Eu não consigo
entender nada". O redesenho aprovado custou um ciclo inteiro.

## What Changes

- Skill nova `ui-design`, categoria `frontend`: ler quem usa, falar a língua dele, assumir uma aparência, cumprir um piso
  de acessibilidade e provar com capturas em duas larguras.
- `references/`: `floor.md`, `copy.md`, `refused-patterns.md` e `sources.md`, com as fontes fixadas por commit.
- Registro no plugin `ai-skills-frontend` e no README; o catálogo passa a 41 skills.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: ADDED "UI design has a canonical home".
- `skills-authoring`: "Single canonical home per rule" ganha a entrada da `ui-design`.

## Impact

- Skills afetadas: `ui-design` (nova); `react-api-client` e `fivem-nui-react` ganham uma linha de referência (patch). Nenhum script, hook ou chamada de rede.
