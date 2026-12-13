# Change: A verificação acompanha o que a mudança pode quebrar

## Why

Uma mudança pequena passa hoje pelas mesmas verificações de uma grande. O `execute-backlog` manda rodar tudo o que o repositório declara e
repetir o conjunto a cada correção, e o `bug-hunter` aplica a lista inteira a "any change, any stack". Medido em 2026-12-13 sobre 1147
pull requests: até 50 linhas, 17 min sem revisão adversarial e 34 min com ela. Correlação, não prova de causa.

## What Changes

- `execute-backlog`: três níveis de verificação, `local`, `area` e `full`, escolhidos pelo que a mudança alcança e nunca pelo número de
  linhas. O plano mostra o nível, a razão, o que roda e o que fica de fora. Só a pessoa baixa um nível.
- `execute-backlog`: uma lista do que é sempre `full`, e uma execução completa da suíte antes do merge em qualquer nível.
- `execute-backlog`: depois de uma correção, só o que ela tocou é conferido de novo.
- `bug-hunter` e o agente `bug-hunter-analyst`: a profundidade segue o nível recebido.
- `openspec-drivezone`: o grupo adversarial continua obrigatório, e a profundidade dele segue o nível.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Backlog execution skill" e "The adversarial rite separates enumerating, generating and scoring".

## Impact

- Skills: `execute-backlog`, `bug-hunter` e `openspec-drivezone`. Agente: `bug-hunter-analyst`. README.
- Nenhuma skill entra, sai ou muda de nome. Nenhum script e nenhuma chave de configuração novos.
- Vale em todo projeto que usa as skills, a partir da sessão seguinte à atualização dos plugins.
