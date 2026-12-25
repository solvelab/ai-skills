## Context

O catálogo publica três agentes, todos só de leitura e com contrato de saída fixo. Falta o que compara a entrega com o
pedido. O risco próprio dele é inventar objeção: um agente mandado discordar sempre acha algo.

## Goals / Non-Goals

**Goals:**
- Dizer, com evidência, se a entrega responde ao pedido, e o que falta.
- Poder responder que a entrega se sustenta, mostrando o que foi tentado.

**Non-Goals:**
- Ser portão. Ele aconselha; a pessoa decide.
- Achar como o código quebra, provar um fato isolado ou auditar uma skill.

## Decisions

- **D1. Agente, e não skill.** Lê uma entrega inteira para devolver uma página (peso); precisa do pedido e da entrega,
  não da conversa (separável); devolve forma fixa, com evidência que quem chamou pode abrir (contrato).
- **D2. Quem chama não manda a defesa do autor na primeira rodada.** Lida antes, ela leva o leitor a concordar.
- **D3. A ordem das perguntas feitas é fixa; a ordem das respondidas é por gravidade.** As sete perguntas de FR2 guiam
  a leitura. Na saída vem primeiro a mais grave; pedido e entrega que não casam são sempre a primeira.
- **D4. Lacuna e melhoria são seções separadas.** Lacuna: o pedido não foi atendido. Melhoria: foi, e poderia ser melhor.
- **D5. A segunda rodada serve ao mesmo agente ou a um novo.** O contrato pede as perguntas anteriores junto com as
  respostas, então não depende de memória. Não há terceira rodada nem lista nova.
- **D6. `Bash` declarado, só com comandos de leitura no texto.** Igual a `bug-hunter-analyst`: sem ele não há `git diff`
  nem `git log`. A restrição é do texto, não do harness.
- **D7. `model: inherit`.** Quem chama informa modelo e esforço (`agent-delegation`).
- **D8. A prova roda em sessões isoladas, sem histórico do git nem rede para as ferramentas.** O erro de cada entrega
  ruim está escrito em issues posteriores deste repositório público; com acesso a elas, a leitura não prova nada.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Testes de admissão, menor privilégio, contrato de saída | `agent-delegation` | already canonical; a razão da admissão fica em `docs/en/ARCHITECTURE.md` |
| Pesquisar antes de afirmar, rotular o que não foi provado | `verify-before-claiming` | link a partir do agente |
| Atacar código | `bug-hunter` | link a partir do agente, que nomeia `bug-hunter-analyst` e segue |

## Risks / Trade-offs

- O agente inventa objeção → `holds` é veredito válido, pergunta sem evidência sai marcada como dúvida, e a prova conta
  as objeções sem fundamento.
- Seis entregas não medem uma taxa de acerto → o registro diz o que cada leitura achou e não publica porcentagem.
- Os casos vêm deste repositório e são quase todos mudanças em arquivos → o registro diz que outros tipos de entrega
  não foram provados.

## Open Questions

- Se `claude -p` com as personalizações do usuário desligadas ainda carrega um agente vindo de `--plugin-dir`. Conferir
  sem custo, contra um servidor local, antes da primeira sessão paga.
