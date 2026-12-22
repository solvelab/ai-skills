## Context

Lido e executado em 2026-12-22 no commit `1ca8bab`. As saídas estão em `tasks.md`, E.2. A mudança foi ensaiada numa cópia do repositório.

## Goals / Non-Goals

**Goals:** o título proibido relatado nas formas com cerquilhas da issue; um arquivo ruim é sempre um achado e nunca esconde os outros.

**Non-Goals:** título proibido novo; um leitor completo de Markdown; editar o detector de nomes em `skills/code-locale`.

## Decisions

- **D1 — O padrão de C8 continua uma linha só, de nível 2.** Recuo de 0 a 3 espaços, espaços ou tab depois de `##`, e cerquilhas de fechamento
  só depois de espaço ou tab. Entre as palavras do título vale mais de um espaço, porque a página mostra um só. `## Usage##` fica de fora: na página, o texto do título é "Usage##". `### Usage` também: é outro título, e a
  issue exclui títulos novos.
- **D2 — `renders_heading` de `validate-agents.py` não é reaproveitada.** Ela responde se existe um título exigido e segue listas e blocos
  cercados. Aqui o padrão de uma linha já concorda com o CommonMark em 20.000 de 20.000 textos com título fora de lista, bloco cercado e HTML. Esses textos não tinham espaço Unicode, e foi ali que a revisão achou a falha (D10).
- **D3 — O bloco cercado fica como está e é dito na checagem.** Um `## Usage` dentro de um bloco cercado já é relatado hoje. É o erro contrário
  ao desta issue: acusa demais, não de menos, e o autor vê a mensagem. As formas novas herdam esse comportamento. Retirar os blocos com o
  padrão que o script já tem poderia esconder um título real, porque ele emparelha mal alguns blocos (#432). Vai para a lista final.
- **D4 — O arquivo ilegível é lido com caracteres de substituição, depois de relatado.** As outras checagens seguem sobre o texto, e C11 ainda
  vê os links dele; pular o arquivo faria as páginas que só ele cita aparecerem como órfãs. O achado é sempre registrado.
- **D5 — A leitura e o relato ficam em dois lugares.** `read_page` lê para todos os que leem (`main` e C11, quatro chamadas); `check_readable`
  relata uma vez por arquivo. Relatar dentro da leitura repetiria o achado, porque C11 relê os mesmos arquivos.
- **D6 — `OSError` entra junto.** Uma pasta chamada `x.md` e um link quebrado em `references/` encerram a checagem na mesma chamada. É o mesmo
  defeito, e `validate-agents.py` já trata os dois tipos.
- **D7 — C9 recebe a lista dos arquivos legíveis.** O detector roda num processo à parte, termina com traceback no mesmo byte, e C9 lê essa
  saída como "nenhum achado". O detector já aceita vários caminhos. O arquivo ruim fica sem C9 até ser corrigido, e já é um achado.
- **D10 — O que a revisão adversarial mudou.** A primeira versão tinha duas regressões que deixavam passar o que antes reprovava: a página
  ilegível atrás de uma pasta que é um link (lida por `main`, não por `check_readable`) e o título seguido de um espaço Unicode. E tinha uma
  que reprovava à toa: ` ## Usage` dentro do cabeçalho YAML. Agora `check_readable` olha tudo o que as checagens leem, o fim da linha volta a
  aceitar qualquer espaço e C8 lê só o corpo. Entraram também, por serem o mesmo defeito: o nome de arquivo que não é UTF-8, que desligava
  C9 e encerrava a impressão dos achados, e o link para fora da skill, que encerrava C11.
- **D8 — O achado se chama `unreadable file`, sem número.** Não é uma regra de escrita, é a condição para todas elas. A lista C1–C13, que
  `docs/en/ARCHITECTURE.md` publica com a contagem, continua certa.
- **D9 — O delta fica em `skills-authoring`, e não em `skills-catalog` como a issue previa.** O requisito que proíbe os títulos já mora lá, com a
  lista deles. A leitura do arquivo ganha um requisito próprio na mesma casa, a da checagem das regras de escrita. `agents-catalog` manda
  corrigir as duas checagens juntas, mas não diz o que a das skills faz com um arquivo que não é UTF-8.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Quais títulos uma skill não pode ter | `skills-authoring` (spec) | já é a casa; esta mudança a modifica |
| Corrigir as duas checagens juntas | `agents-catalog` (spec) | já é a casa; citada em D9, sem edição |
| Corrigir a causa para todos os que chamam | `lean-code` | já é a casa; aplicada em D5 e D7 |
| Detector de nomes | `code-locale` | já é a casa; chamado de outro jeito, sem edição |

## Risks / Trade-offs

- **Os caracteres de substituição esconderem o defeito.** → O achado é registrado antes de qualquer outra checagem, e o código de saída é 1.
- **Um título proibido escapar.** → Continuam de fora, escritos na checagem: na linha do marcador de uma lista, em item com recuo maior que 3,
  em citação, sublinhado e com ênfase no texto.
- **Um `SKILL.md` sem nenhum texto aproveitável gerar achados a mais** (UTF-16, uma pasta, um link quebrado). → Aceito: C4, C5 e C11 também
  reclamam, mas o achado do arquivo está junto e diz o caminho.

## Open questions

- Nenhum teste foi feito na página do GitHub. A referência usada é o `commonmark 0.31.2`.
