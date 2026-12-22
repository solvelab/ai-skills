# Change: Alinhar o código de referência das skills de backend e de jogo com o texto delas

## Why

A auditoria de 2026-12-22 no Opus 5.6 (issue #408) achou dez lugares, em sete skills, em que uma referência e o `SKILL.md` se contradizem, ou
em que o texto aponta para algo que não existe mais. Os dez foram conferidos no commit `29c1e7b`, e os que podem rodar foram rodados com o
bloco extraído do markdown. Os dez continuam no texto; em dois, a execução mostrou que a correção proposta era a errada:

- `assettoserver-ops` (R3): a auditoria diz que o script aceita menos clientes que vagas. O script em uso recusa os dois lados desde
  2026-08-03. O que ele não confere são os índices, o `MODEL` em `CARS` e a flag de cada bloco.
- `helm-migration` (R8): a auditoria pede `protocol: TCP` no exemplo de porta única. O template não lê `protocol` em `deployment` nem em
  `cronjob`, e é o tipo de workload, não o YAML de origem, que decide o formato de `ports`. O exemplo 2 da referência não renderiza.

## What Changes

- `assettoserver-plugin`: o csproj não tem mais versão padrão de framework; sem versão detectada, um alvo do MSBuild e o script de publicação
  param com uma mensagem clara. A descrição deixa de chamar a injeção de dependência de proibida pelo host.
- `assettoserver-ops`: a lista de edição de vagas diz o que o `validate-config.sh` confere e o que fica para a pessoa; a lista de
  pré-lançamento passa a dizer que `MAX_CLIENTS` é igual ao número de blocos.
- `fivem-lua`: um resource fora da ordem de boot nunca começa e não gera erro, como o `SKILL.md` já dizia; provado num FXServer.
- `fivem-fallback`: sai a referência a um laço que não está mais no arquivo; o registro de verificação ganha a execução do cliente atual num servidor.
- `fivem-nui-react`: a resposta imediata do callback é só um recibo, e o texto diz como o resultado chega à UI.
- `helm-migration`: campo sem lugar no template é relatado, não emitido; `ports` segue o formato que cada workload lê; o exemplo 2 renderiza.
- `python-rest-api`: a tabela diz 422 e 400 e quando cada um sai; o erro leva `details`, a chave do próprio schema, também com valores `Decimal`.
- `skills-catalog`: MODIFIED **Backend examples hold on the databases and inputs their text names** e **Game skills agree with the source of
  the project they describe**.

## Deliberately not done

- O cliente HTTP de `fivem-fallback`: fora do escopo da issue, sem edição no código.
- Exemplos ou assuntos novos.
- O template do chart, que fica em outro repositório e não aceita um Deployment sem porta.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: MODIFIED **Backend examples hold on the databases and inputs their text names** (corpo de erro, corpo aninhado, render do
  Helm) e **Game skills agree with the source of the project they describe** (framework do plugin, validador, ordem de boot, recibo do NUI).

## Impact

- `skills/assettoserver-plugin`, `skills/assettoserver-ops`, `skills/fivem-lua`, `skills/fivem-fallback`, `skills/fivem-nui-react`,
  `skills/helm-migration`, `skills/python-rest-api`, as cópias geradas e, no arquivamento, `openspec/specs/skills-catalog/spec.md`.
- A composição do catálogo não muda.
