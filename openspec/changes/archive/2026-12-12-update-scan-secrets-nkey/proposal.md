# Change: O scan-secrets acusa seed NKEY

## Why

Um seed NKEY commitado passa pelo CI de todo repositório que pina o scanner, porque nenhuma classe de `PATTERNS` o
reconhece (issue #268). O Mantis usa seeds NKEY em três repositórios.

## What Changes

- Classe nova `NKEY seed` para os seis tipos: usuário, conta, operador, servidor, cluster e curva.
- O que decide é o checksum que o próprio seed carrega. `SU` seguido de 56 `A` não é acusado, porque não abre nada.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-authoring`: requisito novo para a classe NKEY.

## Impact

- Skills afetadas: nenhuma. Composição do catálogo inalterada.
- Quem pina o scanner recebe a classe ao re-pinar.
