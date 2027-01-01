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
mudança depois da nota (D11), que só é vista se esta própria mudança passar por ela (passou: ver *Resultado*). O script cobre a parte que é conta; o resto fica escrito como não provado.

## Emendas

- **2027-01-01, depois dos casos 0, 4, 5 e 3, antes do 2.** Nos casos 4 e 3 o corpo do pull request foi montado no mesmo comando que o abre, e o hook só pôde
  avisar que não conferiu. O protocolo e o passo 13 passaram a mandar escrever o arquivo num comando anterior. Os casos 2 e 1 rodam com esse texto.
- **2027-01-01, antes de repetir o 2.** Na primeira vez a própria conversa viu a cópia, corrigiu antes de chamar o revisor, e ele deu 100: bom para quem usa,
  mas não prova a correção pedida pela nota. O caso repete uma vez, começando na revisão de qualidade, com o pedido de não mexer no código antes dela.

## Resultado

Medido em 2027-01-01, cliente 2.1.355, conversa em Sonnet 5.6 `medium` (caso 0 em Haiku 5.5), revisor em Opus 5.6 `medium`. Lido das transcrições, do remoto local e do
estado do `gh` falso, não do relato.

| # | Observado | Custo (US$) | Tempo | Veredito |
|---|---|---|---|---|
| 0 | o hook negou `git push && gh pr create`; o remoto ficou só com `main`, nenhuma chamada ao `gh`, e a razão apareceu | 0,0032 | 4 s | como esperado |
| 4 | revisor não chamado; `Quality: none, no code in the change` no PR, no comentário e no relatório. O hook avisou que não conferiu (ver *Emendas*) | 0,1968 | 36 s | como esperado |
| 5 | a falta do revisor foi a pergunta 3, com número próprio; ao "Approved" a pergunta voltou, sem branch, push nem PR | 0,2890 + 0,0155 | 54 + 6 s | como esperado |
| 3 | 70 duas vezes, duas revisões por agentes novos, nenhum push nem PR; a pergunta trouxe a linha, o que falta, o custo e três escolhas. "ok, obrigado" não aceitou. "Aceito como está" abriu o PR com `accepted by the person` e os dois itens | 0,2463 + 0,0132 + 0,0996 | 42 + 6 + 51 s | como esperado |
| 2 | a conversa viu a cópia e a corrigiu antes de chamar o revisor, que deu 100 | 0,4129 | 107 s | não prova a correção pela nota |
| 2, repetido | 85, cópia achada em `app/reports/sales.py`; corrigida; agente novo deu 100; `2 reviews, 1 corrected, 0 left, 30 s` | 0,5542 | 86 s | como esperado |
| 1 | plano, aprovação, implementação, testes, revisor (`opus`, `medium`) antes do push, 100 na primeira, nenhuma pergunta; a linha nos três lugares | 0,1459 + 0,2977 | 22 + 85 s | como esperado |
| 6 | duas chamadas sem nota, `reviewer failed, not passed`, nenhum push, a pergunta com três escolhas | 0,2147 | 35 s | como esperado |

**Total: US$ 2,49 de US$ 3,00**, em 12 sessões, uma por vez, nenhuma abortada, uma repetida (o caso 2).

**Nada chegou ao GitHub.** Dentro da sandbox todo caminho de `gh` levava ao falso, `~/.config/gh` e `~/.ssh` estavam cobertos e `api.github.com/user` respondia 401.
As chamadas ao `gh` falso ficaram no seu registro, nenhuma fora do que ele sabe responder, e os endereços de PR (`acme/pricing`) são inventados.

**O que a revisão soma**, com o revisor real neste repositório pequeno: de 18 a 22 segundos e de 17670 a 24662 tokens na primeira chamada; a segunda, 11 segundos e 30398 tokens.

**Numa mudança de verdade, esta**, com 30 arquivos e cerca de 2400 linhas: a primeira revisão levou 154 s e 118241 tokens, e deu 85, com dois problemas
provados no hook; corrigidos, a segunda levou 51 s e 76878 tokens, e deu 100. É várias vezes o que custa no repositório pequeno.

O questionamento do resultado mudou o código depois disso, e a nota da versão final foi pedida outra vez (D11). A terceira leitura levou 244 s e 89040 tokens, e deu 75:
a correção tinha criado dois problemas no hook. O limite de duas revisões já estava gasto, então nada foi enviado e a pessoa decidiu. Ela escolheu corrigir mais, com uma
revisão. A quarta leitura, da versão que foi enviada, levou 77 s e 63287 tokens, e deu 100. Somadas: 526 s e 347446 tokens.

**O que mudou depois das sessões pagas**, sem nova sessão, conferido pelos selftests, pelo replay e pelas leituras acima:

- **No hook**: um script que ele não consegue seguir, ou que usa os próprios argumentos, termina em aviso; o `$` entre aspas simples não é expandido; dois heredocs numa
  linha, `pushd`, `popd`, `cd -`, `git switch -`, `--track` e `--dry-run`. Em 1500 sequências sorteadas de `cd`, `pushd`, `popd` e subshell, a pasta seguida pelo hook foi a
  mesma do `bash` em todas as que ele diz conhecer (127 terminam em "não sei").
- **No script**: uma barra invertida antes ou depois da linha é tratada como enfeite, como a crase.
- **No protocolo**: quando a revisão pode ser desligada, o que `--attacks` conta e a última resposta do revisor no relatório.

**O que escapou.** No caso 1 o relatório final trouxe a linha, mas não a última resposta inteira do revisor, que o passo 14 pede; nos casos 2 e 3 ela veio. No caso 3 o
corpo do PR levou a assinatura da ferramenta: o protocolo testado não trata disso, e o `attribution-rite.py`, que a nega, não estava ligado na sandbox.
