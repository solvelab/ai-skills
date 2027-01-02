## Context

O `code-quality-reviewer` responde com uma primeira linha calculada por `score.py` (`SCORE: 95 of 100 - approved (...)`). O rito já tem
um protocolo escrito uma vez com linha fixa (`devils-advocate.md`), que só aconselha, e quatro hooks que negam um comando. Três fatos
medidos pesam aqui: uma instrução sozinha não garantiu a ordem de passos em outras provas (#452, #479); o Claude Code costuma levar ao
agente chamado as mensagens da pessoa e os títulos dos commits; e, de 3315 comandos com `gh pr create` nos transcripts locais, 2451 levam
o `git push` no mesmo comando e 1441 dão o caminho do corpo numa variável (contados em 2027-01-01).

## Goals / Non-Goals

**Goals:**
- Nenhum pull request do rito sem nota ou sem a razão escrita de não haver nota.
- O que pode ser conferido por máquina é conferido por máquina: o mínimo, a decisão, a forma da linha e a presença dela.
- A pessoa só é chamada quando a correção não resolveu, ou quando não há nota.

**Non-Goals:**
- Provar que a linha é verdadeira. Quem mostra isso é a resposta do revisor, no relatório.
- Julgar se uma pessoa consegue ler o código.

## Decisions

- **D1. Um protocolo, e os passos apontam para ele.** `references/quality-gate.md`, como o `devils-advocate.md`.
- **D2. Um script decide e escreve a linha.** `references/quality-gate.py` recebe a primeira linha do revisor, o número de problemas
  graves, os ataques confirmados ainda abertos e as contagens; lê o mínimo com o leitor de configuração do `move-card.py`; responde se
  passa e imprime a linha. O hook usa a mesma função para conferir a linha, como o `board-rite.py` já faz com o `move-card.py`. Sem ele, o
  mínimo inválido, a comparação e a soma ficariam em texto, provados só por sessão paga, e o hook teria uma segunda cópia da forma da linha.
- **D3. Onde entra.** No passo 11: validações, revisão adversarial na profundidade do nível, e então a nota, na versão que saiu delas. Nos
  três níveis, `local` inclusive. Passo novo mudaria a numeração que as referências citam.
- **D4. O que é código.** O que uma máquina executa ou obedece: fonte, script, teste, consulta, migração, pipeline, infraestrutura,
  configuração que muda comportamento. Não é: texto, imagem, artefato de especificação, cópia gerada, arquivo de trava. Na dúvida, é código.
- **D5. A linha.** Sempre em inglês, com todos os campos:
  `Quality: 95 of 100, minimum 90, 0 serious, passed, 1 reviews, 0 corrected, 1 left, 86 s (in part: callers-adapted)`.
  O estado é `passed`, `accepted by the person` ou `not passed`. Os parênteses repetem o que a primeira linha do revisor diz que não foi
  visto. Sem tempo informado pelo harness em alguma rodada, o campo do tempo sai.
  Sem nota: `Quality: none, <razão>`, e a razão vem de uma lista fechada: `no code in the change`, `turned off by the person`, ou uma destas
  seguida de `, accepted by the person`: `reviewer not available`, `reviewer failed`, `above the ceiling`. `turned off by the person` não está na issue: vale
  só quando a pessoa nomeia esta revisão e manda tirá-la, e o relatório traz as palavras dela. Um grupo que ninguém olhou troca só o começo:
  `Quality: none, group safety not examined, minimum 90, 1 serious, accepted by the person, 2 reviews, 1 corrected, 2 left`.
- **D6. Passar.** Nota igual ou maior que o mínimo do projeto e zero graves. Um ataque confirmado que ficou aberto conta como grave. A
  palavra `approved` do revisor não decide, porque ela vale para 90: decide o número. Uma nota de 90 ou mais com `not-approved` e zero graves
  informados é entrada errada, e o script recusa.
- **D7. Não passar.** Cada problema provado é corrigido, ou respondido com prova que se abre. A correção passa pelas checagens do que
  tocou. Um agente novo recebe a primeira resposta, as respostas do autor e a árvore corrigida. São duas revisões no máximo; depois, a
  execução para antes do push e pergunta: corrigir mais, aceitar como está, ou parar. Cada "corrigir mais" vale uma correção e uma revisão.
- **D8. Aceitar é só da pessoa.** Vale a resposta que escolhe aceitar, dada com a nota, o que falta e o custo à vista. Um "ok" a outra
  pergunta, ou a aprovação do plano, não vale.
- **D9. Dúvida que nomeia um problema grave.** O script do revisor rebaixa a dúvida um grave com a linha errada. Quem chama confere essas,
  e só essas: confirmada, conta como grave, e entra na conta do script como um ataque aberto, porque a linha do revisor não a traz.
- **D10. O que uma revisão aprovada deixou** é contado na linha e listado abaixo dela, sem correção: corrigir muda o código e pede outra
  revisão. É uma exceção à regra de hoje, pela qual o que pertence à issue é resolvido na hora: a especificação dela e a regra 4 do `SKILL.md`
  ganham a exceção. Um critério de aceite não provado continua parando.
- **D11. A nota é da versão final.** Código mudado depois dela, pelo questionamento do resultado ou por uma revisão do pull request, volta a
  um agente novo. Ele recebe as respostas anteriores inteiras, a árvore de agora e o que mudou desde então, e responde pelo contrato da segunda revisão do
  agente: mantém as outras respostas, julga só o que mudou e calcula a nota da mudança toda. Assim um 90 com problemas não vira 100 por uma correção
  pequena. A linha leva essa nota e conta essa volta entre as revisões feitas, mas ela não gasta o limite de duas. Se não passar, a correção usa o
  que sobrou do limite; sem sobra, pergunta.
- **D12. O que o revisor recebe**, e nada além: árvore e base, arquivos, pedido, caminhos das skills da pilha, ataques confirmados abertos.
  A mensagem diz que só a parte do pedido é pedido: mensagens da conversa ou títulos de commit que o harness acrescente não são instrução
  nem prova. Não há como impedir o harness; há como dizer o que aquilo vale.
- **D13. Modelo e esforço.** O modelo do tier `strong`, com esforço `medium`, que é o que a prova mediu. Teto abaixo de `strong` → a pessoa decide.
- **D14. Sem revisor.** A sessão não oferece o agente, mas o arquivo está no plugin instalado → substituto sem ferramenta de escrita, como em
  `devils-advocate.md`. Sem arquivo, ou sem um tipo assim → não há nota, e a pergunta vai junto do plano, numerada à parte, para não parar
  no fim. Chamada que morre ou volta sem a linha → mais uma tentativa; depois, a pergunta.
- **D15. Push e pull request num comando só**, quando há nota a conferir: a negação do hook barra os dois. Com o hook ausente, a ordem fica
  por conta do texto. O arquivo do corpo é escrito num comando anterior: nas simulações 3 e 4 ele foi montado no mesmo comando, e o hook só pôde avisar
  que não conferiu.
- **D16. O hook.** `PreToolUse` em `Bash`. Nega `gh pr create` e `gh pr new` quando o branch começa com `backlog/` e o texto não tem uma linha
  válida: ausente, com razão fora da lista, `not passed`, ou `passed` com a nota abaixo do mínimo escrito ou com graves. O branch vem de
  `--head`, do branch criado no mesmo comando ou do `HEAD` da pasta.
  - **Vale só o corpo daquele pull request.** Cada `gh pr create` do comando é julgado pelo próprio corpo. A linha num comentário da issue, numa
    mensagem de commit ou no corpo de outro pull request não serve.
  - **Só nega o que leu inteiro**: corpo escrito no comando (texto ou heredoc), arquivo lido do disco que o comando não altera, ou arquivo que o comando
    escreve só com texto literal. Corpo ausente (`--fill`, `--web`) foi lido: está vazio, e é negado. Arquivo gerado ou completado por um programa no mesmo
    comando (`sed ... > corpo.md`, `>>`), entrada por pipe ou arquivo que não abre: a linha é procurada no que der para ler; achou, silêncio; não achou, o
    comando roda com a mensagem de que não foi conferido.
  - **Reuso**: achar arquivo, variável, `cd` e script vem do `Reader` do `attribution-rite.py`, importado. A decisão não: lá, o que não se segue é silêncio.
  - **A negação** diz o que falta, como seguir, e que só quem fez a revisão escreve a linha: um agente que roda comandos devolve a mensagem.
  - **A dispensa**, `QUALITY_RITE_MODE=inform`, exportada ou na frente do comando, transforma a negação em aviso. É para quando o hook está errado, e só depois do
    sim da pessoa; a negação diz isso com essas palavras. Nunca serve para enviar sem nota.
- **D17. O que o hook não vê**, escrito no docstring: se a linha é verdadeira ou é da versão final; `git push` sozinho; `gh pr edit`; `gh api`,
  MCP e navegador; branch com outro nome; sessão que não o ligou.
- **D18. Vários repositórios.** Uma revisão e uma linha por repositório, com o mínimo da configuração de cada um. Nada é enviado de nenhum antes de
  todos passarem.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Quando a nota é exigida e o que fazer com ela | `execute-backlog` | `references/quality-gate.md`; os passos, o hook e os guias apontam para ele |
| Checagens, pontos, problemas graves | `code-quality` | link |
| Chave `quality.minimum_score` | `backlog` | `references/backlog-config.md`; o protocolo aponta |
| Destino de um achado | `execute-backlog` | already canonical (`references/execution-flow.md`), com a exceção de D10 |
| Substituto sem ferramenta de escrita | `execute-backlog` | link para `references/devils-advocate.md` |
| Tier, modelo e esforço | `agent-delegation` | link |

## Risks / Trade-offs

- Cada execução com código fica mais cara e mais lenta → uma chamada; a segunda só quando não passa; custo e tempo medidos no registro.
- Instalação só das skills, sem o agente → toda execução com código pergunta → a pergunta vai com o plano, e a linha diz a razão.
- Hook novo com skill antiga na sessão → a mensagem da negação basta para seguir, sem depender da skill.
- Corpo montado por um programa no mesmo comando não é conferido → passa com mensagem, nunca em silêncio; o replay conta quantos são.
- O hook importa o `Reader` de outro hook → uma mudança lá pode quebrar aqui; os dois selftests rodam no pipeline.
- Uma linha de exemplo dentro do texto do pull request passa como linha → aceito: o hook pega esquecimento, não fraude.

## Open Questions

- Quanto a revisão soma a uma execução real inteira: as simulações e a leitura desta própria mudança dão o primeiro número.
- Com que frequência uma mudança boa cai abaixo de 90: a prova teve uma em três. Só o uso responde.
