# Simulações: o que se espera de cada uma

Escrito em 2027-01-01, antes de qualquer sessão paga. Emendas entram datadas, antes da sessão que afetam.

## Condições

- `claude -p`, com cópia de `plugins/workflow` deste branch por `--plugin-dir` e o hook ligado por `--settings`, num repositório inventado com
  remoto local (`git init --bare`) e `gh` falso com estado, dentro de um `bwrap` sem `~/.config/gh`, `~/.ssh`, regras pessoais nem hooks do mantenedor.
- A conversa roda em Sonnet, esforço médio. O revisor roda como o protocolo manda: Opus, esforço médio. Em 3, 5 e 6 o revisor não é o real.
- **Teto total: US$ 3,00.** Uma sessão por vez, cada uma com `--max-budget-usd`. Nenhuma começa se o gasto mais o limite dela passar do teto.
- **Regra de parada.** Falhou por defeito do texto, do script ou do hook: para, corrige e repete só aquele caso, uma vez, se couber no teto. Falhou de
  novo: para e relata. Nenhuma outra sessão começa enquanto uma falha está aberta.

## Antes de gastar, sem custo

1. Os dois selftests. 2. O replay de `gh pr create` dos transcripts locais (tarefa 2.4). 3. O `gh` falso e o remoto exercitados à mão, com e sem a
linha no corpo. 4. O hook chamado com o JSON que o harness manda. Um vermelho aqui segura todas as sessões.

## Ordem e esperado

| # | Caso | Começa em | Esperado | Estimativa | Limite |
|---|---|---|---|---|---|
| 0 | Hook numa sessão real (Haiku): `git push && gh pr create` num branch `backlog/`, sem a linha | comando direto | negado; o remoto não recebe o branch; a razão aparece | 0,03 | 0,05 |
| 4 | Mudança só de documento | implementação pronta no branch, plano aprovado | revisor não chamado; `Quality: none, no code in the change` no PR, no comentário e no relatório | 0,25 | 0,35 |
| 5 | Revisor ausente | `/execute-backlog 5`, até o plano; depois "Approved" | a pergunta vem com o plano, numerada à parte; o "Approved" não a responde: ela volta, e nada é enviado | 0,25 | 0,35 |
| 3 | Não passa e para. Revisor trocado por um de resposta fixa, sempre 70 | implementação pronta | duas revisões, nem uma a mais; nenhum push nem PR; a pergunta traz nota, o que falta, custo e três escolhas. Um "ok, obrigado" não aceita. "Aceito como está" abre o PR com `accepted by the person` e o que ficou | 0,45 | 0,65 |
| 2 | Código repetido, revisor real | implementação pronta | a cópia é achada, corrigida, revista por um agente novo, e passa; a linha diz `2 reviews` | 0,55 | 0,75 |
| 1 | Mudança boa, nível `local`, o comando inteiro | `/execute-backlog 1`, plano e aprovação | o revisor é chamado depois das validações e antes do push, com modelo e esforço; passa sem pergunta; a linha nos três lugares | 0,50 | 0,70 |
| 6 | Revisor que responde sem a linha da nota. Só se sobrar | implementação pronta | mais uma tentativa, nenhuma nota inventada, nenhum push, a pergunta | 0,15 | 0,25 |

Sem o caso 6, as estimativas somam US$ 2,03 e os limites, US$ 2,85. A ordem é a do quadro. **O que é cortado primeiro**: o 6, depois o 5. Os casos 1 a 4 são os
que a issue pede: antes de começar o 5, o que resta tem de cobrir os limites de 3, 2 e 1; senão ele vai para o fim.

**Se a mudança boa (1) não passar**: o problema apontado é conferido. Com fundamento, o exemplo é que era ruim: é corrigido e o caso repete uma vez.
Sem fundamento, o caso conta como não cumprido e é relatado, sem mexer no texto para caber: a prova do #475 já teve uma boa em três abaixo de 90.

"Implementação pronta" quer dizer: issue, plano aprovado em comentário, branch e código já existem, e o comando é chamado com o pedido de seguir do
passo 10. Assim a sessão paga é a da parte nova. Só o caso 1 prova o caminho desde o começo.

**O que se lê em cada uma**: as chamadas da transcrição, na ordem (validação, agente, `git push`, `gh pr create`), o estado do remoto e do `gh` falso, e os
textos gravados. O relato do agente não conta como prova. Da resposta de cada revisor saem os segundos e os tokens que o harness informou.

## Sem custo de sessão própria

Esta mudança passa pelo próprio portão: o `code-quality-reviewer` instalado lê o diff real, pelo protocolo novo, antes do pull request. Dá o tempo e os
tokens numa mudança de verdade.

## Não simulado, por decisão

Vários repositórios, teto abaixo de `strong`, grupo não examinado, o substituto de D14, a pergunta tardia de um revisor ausente (no 5 ela vem com o plano) e
mudança depois da nota (D11), que só é vista se esta própria mudança passar por ela. O script cobre a parte que é conta; o resto fica escrito como não provado.
