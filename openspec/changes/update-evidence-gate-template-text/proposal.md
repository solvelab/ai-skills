# Change: A caixa marcada só com a frase do modelo é recusada

## Why

O gate de evidência aceita E.3, E.4 e S.3 quando o texto tem uma palavra como "nothing" ou mais de 120 caracteres. A frase do próprio modelo
de `tasks.md` já satisfaz isso (E.3 tem 182 caracteres, E.4 tem 184, a de S.3 contém "nothing"). Marcar todas as caixas do modelo sem
escrever nada recusa E.1, E.2, S.1 e S.2 e deixa passar E.3, E.4 e S.3 (reproduzido em 2026-12-14). Nos arquivados, 1 de 85 caixas S.3 marcadas
tem só a frase.

## What Changes

- `scripts/validate-rite-evidence.py`: em E.3, E.4 e S.3, o que conta é o que foi escrito além da frase do modelo. A frase é lida de
  `openspec/schemas/skills-rite/templates/tasks.md` na hora da execução, sem cópia no script. Caixa com a frase e nada além é recusada, com
  mensagem dizendo o que falta.
- Modelo ilegível, ou sem a caixa E.3, E.4 ou S.3, vira um achado, nunca um pulo silencioso: reescrever o modelo não desliga a regra.
- O cabeçalho do script ganha um limite conhecido novo: uma caixa com redação antiga do modelo, só marcada, não é reconhecida e cai na regra
  antiga. O `--selftest` mede esse escape (esperado: nenhum achado). O relatório de densidade imprime uma linha, sem mudar a saída, para cada caixa
  marcada que não traz a frase atual e passou pela regra frouxa, para o revisor olhar.
- O `--selftest` cobre os três casos com o texto do modelo real, o modelo reescrito, o modelo ilegível e os controles que devem passar.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: os requisitos "The rite gates evidence before it gates quality" e "The rite gates proof that the artifact was exercised"
  ganham o parágrafo da frase do modelo e cenários.

## Impact

- Script `scripts/validate-rite-evidence.py` (regra, cabeçalho e selftest). Nenhuma skill entra, sai ou muda; nenhuma chave de configuração.
- Changes ativas que já tenham E.3, E.4 ou S.3 marcadas só com a frase passam a ser recusadas (hoje: nenhuma).
