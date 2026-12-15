# Change: Terminar a execução no merge, não no pull request aberto

## Why

Uma execução do `execute-backlog` para no pull request aberto e o relatório soa como fim. A pessoa arquiva a sessão e o card fica em
revisão até alguém perguntar de novo. Em 2026-12-15 havia dez pull requests dela abertos nos repositórios, dois dos últimos dois dias, um
deles só o arquivamento de uma change. A pessoa já faz o merge pela sessão na maioria das vezes; falta a sessão oferecer o merge e conferir
o resultado. E a skill nunca olha o card depois do merge: o Done fica para o fluxo do quadro, e um quadro sem esse fluxo deixa o card em
revisão para sempre. A #387 pede as duas coisas.

## What Changes

- `execute-backlog`: com o pull request aberto, o relatório final diz que o item não terminou e fecha com uma pergunta de duas respostas,
  "revisar e fazer o merge" ou "eu reviso".
- Novo último passo: no sim, ler checks, conversas de revisão sem resolução e o estado de merge; fazer o merge só com tudo limpo, no laço
  principal, preso ao commit lido; senão, dizer o que bloqueia e parar.
- Conferência de fechamento depois de qualquer merge: issue fechada, card em Done (movido pelo script quando ficou em revisão), release
  onde o repositório publica no merge, branch apagado, branch padrão local atualizado, e, com rito de spec, o arquivamento da change em
  pull request próprio, no mesmo fechamento.
- `move-card.py` ganha `--to done`, recusado para issue aberta.
- Trilho 2, descrição e requisito: de "nunca fazer merge" para "nunca fazer merge sem o sim da pessoa nesta sessão".
- Conjuntos: o relatório de uma parte oferece o merge dela, e a conferência nomeia a parte que ficou livre.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Backlog execution skill" troca "without ever merging" pelo merge com o sim da pessoa, ganha a coluna done na sequência
  e um cenário do script; novo requisito "An execution ends at the merge".

## Impact

- Skill `execute-backlog`: `SKILL.md`, `references/board-sync.md`, `references/move-card.py`, `references/spec-rite.md`,
  `references/split-sets.md`, `references/execution-flow.md`, e as cópias geradas por `generate.sh`.
- `README.md`: as duas linhas que dizem que a skill nunca faz merge.
- Nenhuma skill entra, sai ou muda de nome.
