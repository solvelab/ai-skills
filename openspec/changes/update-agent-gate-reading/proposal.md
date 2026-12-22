# Change: Corrigir seis respostas erradas da checagem dos arquivos de agente

## Why

A checagem existe para um agente quebrado não ser publicado. No commit `69fa4f3` ela aceita três arquivos quebrados, recusa dois corretos e
termina com traceback num sexto, e nesse caso os agentes seguintes não são olhados (issue #432, casos achados ao medir a #418). Os 27
arquivos de `research/strong-effort/results/to-judge.json` que descrevem esses casos foram rodados de novo: 27 de 27 ainda dão a resposta errada.

O traceback contraria o que o requisito publicado já diz ("The gate SHALL NOT end by unhandled exception on malformed input"), e existe
também em `scripts/validate-skills.py`, que lê o mesmo tipo de cabeçalho do mesmo jeito. O mesmo requisito manda corrigir as duas checagens
na mesma mudança; o mantenedor aprovou essa inclusão em 2026-12-22.

## What Changes

- `scripts/validate-agents.py`:
  - um valor que o leitor de YAML não consegue montar vira achado do arquivo, qualquer que seja o tipo da exceção;
  - uma âncora é recusada mesmo sem nada apontando para ela;
  - um cabeçalho vazio (`---` seguido de `---`) é lido como vazio, e não pula para o próximo `---` do corpo;
  - o título exigido vale com 2 a 6 cerquilhas, recuo de até 3 espaços e cerquilhas de fechamento;
  - o bloco de código cercado é reconhecido pelas regras do Markdown, também dentro de uma lista. Sem isto, aceitar o título recuado
    abriria um caminho novo para um título dentro de um bloco de código passar;
  - um `name` que não é texto é relatado pelo tipo. Um inteiro grande demais para o Python imprimir encerrava a checagem dentro da mensagem.
- `scripts/validate-skills.py`: o mesmo traceback, nos dois lugares que leem o cabeçalho (C10 e C13).
- Os dois self-tests: um caso por resposta corrigida.
- `agents-catalog`: MODIFIED **A published agent declares its admission and its privilege**.

## Deliberately not done

- Regra nova sobre o que um arquivo de agente precisa conter.
- As outras cinco correções em `scripts/validate-skills.py`: ver D6 em `design.md`.
- As formas de título sem cerquilha (sublinhada com `---`), dentro de citação ou de bloco HTML: ver D4 em `design.md`.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `agents-catalog`: MODIFIED **A published agent declares its admission and its privilege** — a falha ao montar um valor entra na lista do que
  vira achado; a âncora sem alias e o cabeçalho vazio são ditos por extenso; as formas aceitas do título são enumeradas; a regra que já
  obriga a corrigir a checagem irmã ganha um cenário.

## Impact

- `scripts/validate-agents.py`, `scripts/selftest-validate-agents.py`, `scripts/validate-skills.py`, `scripts/selftest-validate-skills.py` e,
  no arquivamento, `openspec/specs/agents-catalog/spec.md`.
- Nenhuma skill, nenhum agente e nenhuma árvore gerada muda. A composição do catálogo não muda.
- Um pull request com um agente que hoje passa por engano nesses casos passa a ser recusado. Os três agentes publicados continuam passando.
