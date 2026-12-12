# Change: Corrigir fatos vencidos em claude-statusline, sprite-animation e R3F

## Why

A auditoria de 2026-12-12 achou afirmações que não valem mais (issue #293): o percentual de contexto e o `hit_ratio` da
status line mudaram de significado, a saída de exemplo mostra um trecho que o script não imprime, e o Chromium headless
não reporta `reduce` por padrão.

## What Changes

- `claude-statusline`: campos conforme a documentação oficial, exemplos iguais ao que o script imprime e cache do git
  que expira também em bash sem `EPOCHSECONDS`.
- `sprite-animation`: manda sempre definir `prefers-reduced-motion`, sem afirmar um padrão.
- `r3f-lighting` e `r3f-fundamentals`: `<Canvas shadows="percentage">` no lugar de `<Canvas shadows>`.
- `openspec/specs/agents-catalog/spec.md` ganha um Purpose.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: entra o requisito "Tooling skills show what the tool prints today".

## Impact

- Skills afetadas: `claude-statusline` (2.2.1 → 2.2.2), `sprite-animation` (1.0.0 → 1.0.1), `r3f-lighting` e
  `r3f-fundamentals` (1.2.1 → 1.2.2). Composição do catálogo inalterada.
- Quem copiou o `statusline.sh` no macOS precisa copiar de novo para o contador do git voltar a atualizar.
