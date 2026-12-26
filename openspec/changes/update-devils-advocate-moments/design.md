## Context

O protocolo do agente vive em `skills/execute-backlog/references/devils-advocate.md` e tem três chamadores. O único momento fora do rito é a
análise pedida como profunda. A tabela diz que uma recomendação sem esse pedido não é questionada, e uma operação não aparece.

## Goals / Non-Goals

**Goals:**
- Uma decisão cara de desfazer e uma operação num sistema em uso chegam à pessoa já questionadas.
- Uma pergunta simples continua sem chamada e sem linha.
- Sem o agente na sessão, a leitura ainda acontece, ou a pessoa sabe como trazê-lo de volta.

**Non-Goals:**
- Barrar, mudar o texto do agente, ou chamar por padrão em trabalho pequeno.

## Decisions

- **D1. Dois momentos na mesma tabela, uma seção para o que conta.** O critério é o custo de desfazer (decisão) e haver alguém usando o
  sistema (operação), nunca o tamanho do texto. Listas fechadas, com um exemplo de cada lado.
- **D2. Uma proposta, um momento.** Análise que termina numa recomendação cara de desfazer é `decision`: a mensagem leva opções, limites e custo. O que estava
  num rascunho ou plano questionado não volta; a operação, só se tinha os quatro pontos. Fora do rito, cada proposta é uma execução própria.
- **D3. O merge do passo 15 não é operação**, salvo quando publica num sistema em uso e o resultado não foi questionado.
- **D4. A proposta da operação tem quatro partes** antes da chamada: passos, quem depende, volta, e como saber que deu certo. A que falta é completada
  por quem propõe; a que não se consegue completar é dita na proposta. Uma decisão leva a recomendação, as opções comparadas com os números e as
  fontes, os limites conhecidos e o que custa desfazer. Nos dois momentos quem chama é o loop da conversa, e a mensagem diz `under-way`.
- **D5. Ordem direta.** Questiona antes de rodar. Sem pergunta aberta e sem mudança nos passos, a ordem vale e a operação roda. Com algo aberto, ou
  com passos diferentes dos que a pessoa mandou, mostra e espera. É a única espera que o protocolo cria, e ele diz isso onde diz que o agente não barra:
  quem segura não é o veredito, é a ordem, que foi dada sem ver aquele ponto. Passo que só lê não conta como passo novo. Uma ordem que já aceita aquele ponto não é perguntada de novo.
- **D6. Sistema fora do ar.** Primeiro volta o serviço, com a autorização de sempre; depois a leitura, sobre o que foi feito, com o momento `done` na mensagem.
- **D7. Regra permanente.** A da pessoa ou a do projeto pode somar momentos e vence a tabela. O "desligar nesta execução" da pessoa vence a regra.
- **D8. Leitor substituto.** Só quando a sessão não oferece o agente. O arquivo sai do plugin instalado, não da memória: no Claude Code, `agents/devils-advocate.md`
  dentro do `installPath` que `~/.claude/plugins/installed_plugins.json` dá ao plugin, porque o cache guarda também versões velhas. O tipo escolhido não
  tem ferramenta de escrita (`Explore`). A linha termina com `by a stand-in reader, /reload-plugins brings the agent back`. Uma chamada que falhou continua sem segunda tentativa.
- **D9. Sem arquivo**, recarregar não basta, porque a versão instalada não tem o agente: a linha diz `agent not available, update the plugin and run
  /reload-plugins`. O segundo comando só roda digitado pela pessoa.
- **D10. Do merge ao plugin instalado.** A regra pessoal vale assim que a árvore de `~/ai-skills` muda; o protocolo, só depois da publicação e da atualização
  do plugin. O fechamento atualiza o plugin e confere que o protocolo instalado tem os dois momentos.
  Por isso a regra pessoal aponta para o arquivo do próprio clone, por caminho relativo a ela: os dois mudam juntos. As sessões de gatilho mostraram que, sem o
  caminho, o protocolo não era achado.
- **D11. A regra pessoal repete as duas listas curtas** do que conta. Sem elas no contexto, a sessão teria de abrir o protocolo a cada pergunta para saber se
  ele se aplica. O resto fica só no protocolo.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Quando questionar uma entrega, e o que fazer sem o agente | `execute-backlog` | already canonical (`references/devils-advocate.md`); link a partir de `backlog` e da regra pessoal |
| Como questionar | agente `devils-advocate` | already canonical, sem mudança |
| Tier, modelo e esforço | `agent-delegation` | link |

## Risks / Trade-offs

- A regra é carregada e não seguida → sessões novas medem; se falharem, um hook é proposto, não criado aqui.
- `Explore` tem `Bash`, como o próprio agente → a proibição de escrever por comando é a do arquivo que ele recebe, não do harness.
- Cada recomendação que conta fica de um a cinco minutos mais lenta → as listas são fechadas, e a pergunta simples é parte da prova.

- O protocolo e o agente saem no mesmo plugin → uma sessão que só tem a cópia velha do plugin não lê este texto, e o substituto não a alcança. Ele vale para
  quem lê o protocolo de um clone ou de uma versão instalada mais nova que a sessão.

## Open Questions

- Se o agente atual basta para operações e decisões: quatro leituras respondem (`research/devils-advocate/`).
