# Change: Fazer a checagem das skills ver todo título proibido e todo arquivo

## Why

No commit `1ca8bab`, a checagem das skills não vê um título proibido escrito com um espaço antes ou com cerquilhas depois, embora a página
mostre o mesmo título. E um arquivo que não é UTF-8 encerra a checagem com traceback: as skills seguintes não são olhadas e a mensagem não
diz qual é o arquivo (issue #443, achados deixados de fora da #432).

## What Changes

- `scripts/validate-skills.py`:
  - o título proibido (C8) é reconhecido com recuo de até 3 espaços, com espaços ou tab depois das cerquilhas e com cerquilhas de fechamento;
  - um arquivo `.md` de `skills/` que não pode ser lido vira um achado com o caminho e o motivo, e as outras checagens continuam;
  - a checagem de nomes (C9) recebe só os arquivos legíveis. Sem isto, o mesmo arquivo ruim a desliga em silêncio para todas as skills.
- `scripts/selftest-validate-skills.py`: um caso por resposta corrigida e os casos que precisam ficar em silêncio.
- `skills-authoring`: MODIFIED **Triggers live in the description, not the body**; ADDED **The skill check reports a file it cannot read**.

## Deliberately not done

- Título proibido novo, título de outro nível, sublinhado com traços ou dentro de HTML.
- O título dentro de um bloco de código cercado, que hoje é relatado sem ser um título na página: ver D3 em `design.md`.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-authoring`: MODIFIED **Triggers live in the description, not the body** — as formas em que o título proibido é reconhecido são ditas
  por extenso; ADDED **The skill check reports a file it cannot read**.

## Impact

- `scripts/validate-skills.py`, `scripts/selftest-validate-skills.py` e, no arquivamento, `openspec/specs/skills-authoring/spec.md`.
- Nenhuma skill, nenhum agente e nenhuma árvore gerada muda. A composição do catálogo não muda.
- Um pull request com um título proibido nessas formas passa a ser recusado. As 41 skills publicadas continuam passando.
