# Change: Corrigir fatos errados das skills de FiveM e AssettoServer

## Why

Cinco skills de jogo, mais uma referência da `bug-hunter`, contradizem a fonte do projeto que descrevem (issue #277):

- `fivem-fallback`: o callback de NUI roda no cliente e chama um export que só existe no servidor. Com o backend
  saudável, a tela recebe "unavailable". O cliente HTTP só repete em 5xx, mas o FXServer devolve status `0` quando não
  há resposta, então o timeout nunca é repetido.
- `assettoserver-ops`: cita `CSP:` e `Logs:` em `extra_cfg.yml`. As chaves não existem, e o servidor não sobe com chave
  desconhecida.
- `assettoserver-plugin` e `track-dotnet-plugin.md`: dizem que injeção em módulo de comando não funciona. Funciona.
  `BroadcastPacket(msg, sender)` aparece como envio para todos, e na verdade exclui o remetente.

## What Changes

- As cinco skills e suas referências passam a dizer o que a fonte diz na versão fixada.
- `track-dotnet-plugin.md` separa limite do host de regra da casa.
- "Verified against" traz as contagens e as datas das novas conferências.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: entra o requisito "Game skills agree with the source of the project they describe".

## Impact

- Skills afetadas: `fivem-fallback` (1.3.1 → 1.3.2), `fivem-lua` (1.3.3 → 1.3.4), `assettoserver-ops`
  (1.4.0 → 1.4.1), `assettoserver-plugin` (1.5.0 → 1.5.1), `assettoserver-csp-lua` (1.2.0 → 1.2.1), `bug-hunter`
  (2.7.0 → 2.7.1). Composição do catálogo inalterada.
- A proibição de injeção vira regra da casa. Um projeto que a mantém não precisa mudar nada.
