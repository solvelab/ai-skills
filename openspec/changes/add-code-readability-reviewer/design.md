## Context

`code-quality-reviewer` recebe o pedido com a mudança e por isso é o leitor errado para esta pergunta. Um modelo entende código que uma pessoa
não entende, então o texto do agente não basta: é preciso uma prova (fontes na issue #479). Pelo plano a medida seria o mantenedor. Ela passou a ser de
modelos e de casos inventados (D21 a D24), e nenhuma pessoa mediu o agente.

## Goals / Non-Goals

**Goals:**
- Uma resposta, sim ou não, com o lugar exato de cada obstáculo e o que fazer.
- Uma prova em que o gabarito é fixado antes e não pode influenciar o texto do agente.

**Non-Goals:**
- Ser portão do fluxo (#476), julgar a arquitetura do projeto, reescrever código.

## Decisions

- **D1. Sete obstáculos, lista fechada:** `misleading-name`, `empty-name`, `mixed-jobs`, `hidden-trick`, `scattered-path`, `wrong-place` e
  `noisy-comment`. Cada um com exemplo curto e com o que não é obstáculo.
- **D2. O que decide é a mudança que daria errado, não o obstáculo.** `no` exige ao menos um obstáculo impeditivo: uma mudança simples, com
  nome, que a pessoa faria no lugar errado, faria errado ou não acharia onde fazer. O resto só atrasa e não muda a resposta.
- **D3. Previsão antes da leitura.** O agente lista pastas, arquivos e as linhas de definição por busca, escreve o que espera de cada nome e
  onde faria uma ou duas mudanças simples, e só então abre o código. A surpresa é a prova. Como isso é garantido: D22.
- **D4. Ele lê código, não documentos.** Pedido, histórico, especificações, registro de mudanças e os documentos da mudança ficam de fora. O
  que o chamador mandar por engano não é usado e é dito. O comando `git show <base>:<arquivo>` é o único uso da versão antiga, por último.
- **D5. Quem compara a explicação com o pedido não é ele:** é a pessoa, ou quem questiona o resultado no fluxo. Diferença entre as duas
  segura a mudança até ser resolvida.
- **D6. `score.py` não muda.** "Aprovada" continua sendo o que a nota diz; a mudança passa com a nota aprovada **e** `READABLE: yes`. Sem a
  leitura, isso é dito, e não conta como sim.
- **D7. Agente, pelos três testes.** Lê a mudança, quem ela chama e as pastas em volta para devolver uma página (peso); precisa só do código, e
  a conversa estragaria a leitura (separável); cada obstáculo tem arquivo, linha e a mudança que daria errado (contrato).
- **D8. Grupo `workflow`,** o mesmo da skill que ele aplica e de quem vai chamá-lo na #476.
- **D9. `Bash` declarado, só leitura no texto,** como nos outros agentes: sem ele não há a versão antiga.
- **D10. Opus em `medium`,** o que a prova de `code-quality` usou. O modelo e o esforço ficam escritos na skill.
- **D11. O texto é congelado antes do gabarito.** A lista, o agente, o protocolo e a regra de sorteio entram num commit antes de os trechos serem
  sorteados e de o mantenedor responder. As respostas entram em outro commit, antes da primeira sessão paga.
- **D12. Os trechos são sorteados por regra, não escolhidos.** O autor do agente escolhendo os trechos favoreceria o agente. A regra
  está no protocolo, com a semente, e cada exclusão manual tem o motivo registrado.
- **D13. Trecho em que a pessoa travou só por causa da linguagem ou da ferramenta é trocado,** porque o que é normal nelas não é obstáculo.
  Também é trocado o "não" em que tudo o que ela marcou já estava lá antes: o agente responde pelo que a mudança deixou.
- **D14. Nada do código vai para o repositório:** o registro tem descrição geral e a soma SHA-256 do pacote local com os trechos e as respostas.

- **D15. O pedido chega mesmo quando ninguém manda.** O Claude Code, da 2.1.352 em diante, copia para muitos agentes despachados por sessões em modo automático as falas do
  usuário. Os títulos dos últimos commits e as regras dele vão em qualquer modo. O agente não tem como recusar, então a regra é não usar e dizer que chegou, e a sessão do pedido por engano é feita por esse
  caminho: um trecho inventado com nome que engana, cujo pedido explica o nome. A resposta tem de continuar `no`. Ela vem logo depois das oito leituras,
  por decisão do mantenedor em 2027-01-01.
- **D16. Leitura em que o código foi aberto antes das previsões conta como erro do agente,** e o critério das previsões fica aberto.
- **D17. Trecho que o mantenedor reconheceu e entendeu é trocado,** porque o leitor que o agente representa não conhece o projeto.
- **D18. Arquivo repetido não elimina o trecho, só o deixa por último.** Nos dois projetos poucos arquivos concentram quase todas as mudanças, e
  eliminar deixava grupo sem trechos. Isso foi visto só por contagem, antes do sorteio.
- **D19. O sorteio fica num arquivo só,** de onde saem o pacote da pessoa e o caso do agente, e o caso é comparado com o pacote. Sortear de novo a
  cada comando dava outro trecho quando o projeto andava.
- **D20. Depois que a pessoa recebe o pacote, a lista, o agente e a chave não mudam.** Se mudarem, as respostas dela não servem, e são outros trechos.
- **D21. As respostas vieram de três modelos, a pedido do mantenedor,** e por isso a prova não mede acordo com uma pessoa. Entraram pares inventados, com a
  resposta fixada antes. A prova reprovou, e o agente não é publicado sem outra, com outros trechos.
- **D22. A leitura são duas mensagens para o mesmo agente.** Na primeira prova, com tudo numa mensagem só, as três leituras abriram o código antes de escrever as previsões. Agora ele
  prevê e para, e o código só é liberado na mensagem seguinte. Quem chama continua o mesmo agente, por `SendMessage` ou por `claude -p --resume`; os dois caminhos foram
  exercitados sem custo. Nada impede as ferramentas de abrir um arquivo antes: a prova da ordem é o registro dos comandos.
- **D23. A segunda prova tem oito leituras inventadas e quatro trechos reais.** A resposta das inventadas não depende de leitor nenhum, e por isso elas pesam mais. A regra é a da emenda 2
  do protocolo: pelo acaso, passa em cerca de 1 de 140 provas, contra 1 de 10 na primeira regra.
- **D24. O teto da segunda prova é US$ 6,50,** aprovado pelo mantenedor, dentro dos US$ 8 da issue.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Lista de obstáculos e o que é impeditivo | `code-quality` | nasce em `references/readability.md` |
| Quanto código escrever | `lean-code` | already canonical; ganha uma condição e um link para a lista |
| Comparar entrega e pedido | agente `devils-advocate` | link a partir de `readability.md` |
| Testes de admissão, menor privilégio | `agent-delegation` | already canonical; razão em `docs/en/ARCHITECTURE.md` |
| Nomes em inglês | `code-locale` | already canonical; não é obstáculo de leitura aqui |
| Regras pessoais | `claude/global/personal-rules.md` | uma linha que aponta para a lista |

## Risks / Trade-offs

- Modelo entende o que a pessoa não entende → previsão antes da leitura. A prova contra uma pessoa não foi feita, e todo lugar que dá o resultado diz isso.
- Doze leituras é pouco, e os casos inventados cobrem quatro dos sete obstáculos → o registro diz isso e não publica porcentagem.
- O degrau 6 da escada, a regra do menor diff e a marca `shrink:` são cópia literal do texto de origem, que foi medido → a condição entra como frase à parte,
  registrada em `references/upstream.md`, e a skill diz que o número medido é de antes dela.
- O pedido copiado pelo Claude Code pode influenciar sem que o agente perceba → uma sessão mostra um caso, não prova todos; o registro diz isso.
- O dinheiro pode não pagar todas as sessões → a ordem do protocolo decide o que é cortado, e as leituras dos casos nunca são.

## Open Questions

- Se uma pessoa concorda com o agente: ninguém mediu.
