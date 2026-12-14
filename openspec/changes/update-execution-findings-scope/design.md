## Context

Lido em 2026-12-13 no commit `7695d6c`. O protocolo de mudança de escopo do `execute-backlog` tem um caminho só, o mesmo para um desvio pequeno
e para um grande: parar, apresentar, esperar. `verify-before-claiming` diz que defeito sem relação é relatado e não corrigido, e não diz nada
sobre o que tem relação.

## Goals / Non-Goals

**Goals:** a pessoa executa uma issue e recebe o assunto terminado, sem pergunta no que pertence a ela e sem issue nova por causa disso.

**Non-Goals:** mudar a aprovação do plano, as regras de branch ou o movimento do quadro; tratar defeito achado depois do merge; criar issue sem
a aprovação que o `backlog` já exige.

## Decisions

- **D1 — Uma casa.** Os destinos, os casos que perguntam e o registro moram em `execution-flow.md`, no lugar do *Scope-change protocol*. Os
  outros arquivos apontam para lá ou concordam em uma frase. Duas versões da mesma regra foi o que criou a #360.
- **D2 — A ordem dos testes decide.** Primeiro `dropped`, depois `belongs`, depois `unrelated`. Um defeito antigo que esta mudança expôs passa
  nas duas condições, "existiria sem este item" e "foi exposto por ela", e tem de pertencer.
- **D3 — "Dobrar o trabalho" conta a soma.** O tamanho é o do achado junto com o que já foi incluído. Contado um a um, dez achados pequenos
  fariam o item crescer sem fim sem nenhum parar. Depois de um "inclua", o plano ampliado é a nova base.
- **D4 — O item ou a abordagem aprovada que se mostra errada para e pergunta.** Vale para um objetivo ou critério que não se sustenta como foi
  escrito, e para a troca que muda o que a pessoa aprovou: o resultado, a tecnologia ou o risco. Outro jeito de escrever a mesma solução não
  pergunta, como já manda `verify-before-claiming`. Incluir isso sozinho seria trocar o pedido sem avisar.
- **D5 — O que a pessoa separa é um item ao lado, não uma parte da issue atual.** Se a issue já é parte de um conjunto, ele entra como outra
  parte do mesmo pai. Se está sozinha, ela não vira pai: o seu texto não foi dividido, e os seus critérios são conferidos nesta execução. A
  alternativa era fazer dela o pai. O seu pull request deixaria de fechá-la, e o quadro andaria de outro jeito, o que a #361 deixou de fora.
- **D6 — Uma lacuna só é aceita com o motivo de não poder ser resolvida aqui:** um ambiente, uma pessoa, uma decisão ou o tempo. "Abrir com a
  lacuna escrita" deixa de ser opção para o que a execução consegue fazer.
- **D7 — Requisito novo na spec, em vez de mudar "Backlog execution skill".** A #361 previa mudar aquele. Ele já tem mais de duzentas linhas e
  não diz nada sobre achados, e a #363 e a #356 vão mudá-lo em seguida. O conjunto dividido já abriu esse precedente.
- **D8 — Os lembretes dos dois hooks e o comentário final entram.** A busca por texto contrário achou os três fora da lista da #361. Um hook
  põe a sua frase no contexto da sessão: "only what was asked" desfaria a regra na hora em que ela é usada, e "the work becomes a backlog item"
  empurraria "corrige o que a revisão achou" para uma issue nova. O rito do backlog ganha essa exceção, só para o que pertence a um item já em
  execução. A correção que a pessoa pede no que o item entrega é um achado; só um pedido por outro resultado é um item novo.
- **D9 — A revisão independente corrigiu a primeira versão.** Treze pontos, todos no mesmo pull request. Entre eles: o alcance de outro
  repositório também pergunta, uma recusa não volta ao laço da conferência, o que é separado ou deixado de fora sai da branch e aparece como
  lacuna, e um teste já vermelho na base segue a mesma tabela.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Destino de um achado, casos que perguntam, registro | `execute-backlog` (`references/execution-flow.md`) | regra nova, no lugar do protocolo de mudança de escopo |
| Qual lacuna é aceita no pull request | `execute-backlog` (`references/acceptance-tracking.md`) | já é a casa; muda a regra |
| Seguir com um achado separado | `execute-backlog` (`references/split-sets.md`) | já é a casa do conjunto; ganha uma seção curta |
| Trabalho que ninguém pediu | `verify-before-claiming` (*Off-script guard*) | já é a casa; ganha a outra metade e aponta para `execute-backlog` |
| Lembrete de escopo no contexto | `verify-before-claiming` (hook `verify-rite.py`) | uma frase alinhada; sem mudança de comportamento |
| Lembrete do rito do backlog | hook `backlog-rite.py` | uma frase a mais, que aponta para `execute-backlog`; sem mudança de comportamento |
| Criar a issue de um achado | `backlog` | só link |
| Corrigir a causa para todos que chamam | `lean-code` | só link |
| Subir o nível de verificação | `execute-backlog` (`references/validation-matrix.md`) | já é a casa; só link |

## Risks / Trade-offs

- [O item cresce sem fim] → a soma que dobraria o trabalho para e pergunta, e o que não tem efeito concreto é descartado.
- [O pull request mistura assuntos] → `belongs` exige uma das três condições, escrita no pull request.
- [A execução faz algo que a pessoa não queria] → o incluído está visível antes do merge, e os casos sensíveis continuam perguntando.
- [A resposta vem tarde] → os casos que perguntam vão juntos, e o que não depende da resposta continua.
