## Context

Lido e executado em 2026-12-22 no commit `69fa4f3`. As saídas estão em `tasks.md`, E.2. As mudanças foram ensaiadas em cópias dos scripts,
fora do repositório.

## Goals / Non-Goals

**Goals:** as seis respostas certas; um arquivo ruim nunca impede a checagem dos outros; a checagem irmã não morre com a mesma entrada.

**Non-Goals:** regra nova de conteúdo; um leitor completo de Markdown; estender as outras cinco correções a `scripts/validate-skills.py`.

## Decisions

- **D1 — `except Exception`, só em volta da leitura do cabeçalho.** O PyYAML deixa escapar pelo menos quatro tipos que não são `YAMLError`:
  `ValueError` (`2024-13-45`, `!!int x`), `KeyError` (`!!bool x`), `AttributeError` (`!!timestamp x`) e `IndexError` (`!!int ''`). Pegar só
  `ValueError` trocaria um traceback por outro. O tipo e a mensagem entram no achado, para um defeito da própria checagem não ficar escondido, e
  nada além da chamada de leitura fica dentro do `try`. O aviso próprio de aninhamento (`RecursionError`) continua como está.
- **D2 — A âncora é recusada no evento, não no alias.** Todo evento de nó do PyYAML carrega `anchor`, inclusive o alias; um teste só cobre os
  dois. A mensagem deixa de dizer só "alias".
- **D3 — A busca do fechamento começa uma posição antes.** Com `---` na segunda linha, a quebra de linha que o fechamento precisa é a da
  primeira. Começar em 3 e não em 4 resolve, e o resultado é "frontmatter is not a mapping". O caso que já existe no self-test, com os dois
  `---` e nada no meio, continua recusado, mas passa a sair por essa mensagem: a expectativa dele muda junto, de propósito.
- **D4 — O título aceito é o de cerquilhas (ATX), níveis 2 a 6.** Recuo de até 3 espaços, espaço ou tab depois das cerquilhas, e cerquilhas de
  fechamento só depois de espaço ou tab. O nível 1 continua recusado, como hoje. Ficam de fora, escritos no cabeçalho do script: o título
  sublinhado, o que está dentro de citação, o que tem ênfase no texto e o conteúdo de bloco HTML, comentário incluído. Cobrir esses pede um
  leitor de Markdown, e nenhum está instalado no pipeline.
- **D5 — O bloco cercado segue o CommonMark, lido linha a linha.** O padrão de hoje só reconhece um bloco cujo fechamento tem o mesmo recuo e o
  mesmo tamanho da abertura. Medido contra `commonmark 0.31.2` em 40.000 corpos gerados: hoje há 5.792 títulos aceitos por engano; mudando só o
  padrão do título, 8.383. A primeira versão era outro padrão sobre o texto inteiro, sem divergência nesses corpos, que não tinham listas. A
  revisão adversarial mostrou que ele recusava um agente correto com um bloco cercado dentro de uma lista antes do título. Um padrão não sabe
  onde o item da lista acaba, e é lá que o bloco acaba; por isso a leitura passou a ser uma função curta, que segue o item. Ela também
  resolve o bloco aberto na linha do marcador, que ficaria como limite.
- **D6 — Em `scripts/validate-skills.py` só o traceback.** Os outros cinco casos foram testados lá. A âncora passa, mas nenhuma regra das skills
  a recusa. O cabeçalho vazio é separado certo, e quem o recusa é a etapa anterior do pipeline. O script não exige título nenhum; ele proíbe
  alguns (C8), e esse padrão deixa passar ` ## Usage` e `## Usage ##`. Isso existe sem esta issue e vai para a lista final.
- **D7 — A leitura de C13 é corrigida junto com a de C10.** As duas leem o mesmo cabeçalho. Com C10 corrigida e C13 não, a mesma entrada ainda
  termina em traceback. C13 continua em silêncio, porque C10 já relata.
- **D8 — O delta fica em `agents-catalog`.** A regra que obriga a corrigir a checagem irmã já mora no requisito modificado; falta a ela um
  cenário, e é ali que ele entra. `skills-authoring` e `skills-catalog` não têm requisito sobre a robustez da checagem das skills, e criar um
  repetiria a mesma regra em duas casas.
- **D9 — `name` que não é texto é relatado pelo tipo.** `name: 0x` seguido de 5.000 `F` é montado sem erro, e o Python recusa imprimir o
  número: a queda acontecia dentro da mensagem. A forma é conferida antes, como o requisito já pede e como `model` e `color` já fazem.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| O que a checagem de agentes aceita e o que ela aguenta | `agents-catalog` (spec) | já é a casa; esta mudança a modifica |
| Corrigir a causa para todos os que chamam | `lean-code` | já é a casa; aplicada em D7 |
| Nível de checagem e revisão adversarial | `execute-backlog` e `bug-hunter` | já são a casa; aplicadas, sem edição |

## Risks / Trade-offs

- **Pegar demais esconde um defeito da checagem.** → Só a leitura do cabeçalho está coberta, e o achado leva o tipo e a mensagem.
- **A leitura nova recusar um agente certo.** → Os três publicados passam. Contra o CommonMark, 60.000 de 60.000 corpos sem lista concordam e,
  com lista, 48.935 de 49.032. O que ficou sem acompanhar está no cabeçalho do script: linha que continua o item sem o recuo, item vazio e
  número que continua um parágrafo.
- **O bloco sem fechamento agora vai até o fim do arquivo.** → É o que o Markdown faz; um título depois dele não é um título.

## Open questions

- Se o harness do Claude Code lê um cabeçalho vazio como a checagem passa a ler. Não foi medido; a resposta certa do caso vem da issue.
