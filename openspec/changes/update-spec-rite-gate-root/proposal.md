# Change: O gate de spec rite confere o repositório de onde é chamado

## Why

O `validate-spec-rite.py` acha a raiz pelo próprio caminho (issue #260). Rodado da cópia do ai-skills dentro de outro
repositório, ele confere o ai-skills e responde sobre o diff errado, sem aviso.

## What Changes

- O repositório conferido é o do diretório atual, de qualquer profundidade, ou o que `--root <caminho>` indicar.
- Fora de um repositório, ou com uma opção desconhecida, sai com código 2.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "The repository itself is gated, not only its skills" passa a dizer qual repositório é conferido.

## Impact

- Skills afetadas: nenhuma. O CI daqui e o padrão `.rite/` dos consumidores não mudam.
