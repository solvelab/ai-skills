## Context

`code-quality-reviewer` recebe o pedido com a mudança, então já sabe o que o código deveria fazer e não serve para dizer se uma pessoa o entenderia. A issue #479 pedia um segundo
agente, sem o pedido, que respondesse sim ou não. Ele reprovou em duas provas em 2027-01-01. Este documento guarda as decisões do que fica, e as da prova que explicam o resultado.

## Goals / Non-Goals

**Goals:**
- Uma lista curta e fechada do que atrapalha a leitura, com exemplos, no lugar onde quem escreve já procura.
- O registro honesto de por que o agente não foi publicado.

**Non-Goals:**
- Dar um veredito de leitura, ser portão do fluxo (#476), julgar a arquitetura do projeto, reescrever código.

## Decisions

- **D1. Sete obstáculos, lista fechada:** `misleading-name`, `empty-name`, `mixed-jobs`, `hidden-trick`, `scattered-path`, `wrong-place` e
  `noisy-comment`. Cada um com exemplo curto e com o que não é obstáculo.
- **D2. O que pesa é a mudança que daria errado, não o obstáculo.** Serve para escolher o que corrigir primeiro, e não para aprovar ou reprovar.
- **D3. O agente sai, e a lista fica.** A prova mediu o agente, e não a lista. A lista não promete nada que a prova tenha negado: não dá veredito, não tira pontos e não diz que foi medida.
- **D4. `score.py` não muda,** e a skill diz que nota alta não quer dizer código legível.
- **D5. A condição em `lean-code` fica.** Ela não depende do agente: diz a quem escreve que a versão mais curta que ninguém acompanha não é a mais simples.
- **D6. O registro das provas fica inteiro,** com os casos inventados, o sorteio, os dois gabaritos e a reprovação. O texto testado do agente está no commit `0cf3a4ba`, no histórico do pull request; `results-second.md` diz como buscá-lo.
- **D7. O agente mudou uma vez, entre as duas provas,** para ler em duas mensagens, e foi medido de novo em casos novos. Depois da segunda reprovação não foi ajustado. Ajustar e medir nos mesmos casos só mostraria que ele se ajusta a eles.
- **D8. As respostas vieram de modelos, a pedido do mantenedor.** Nos três trechos reais em que o agente errou, ele e os leitores viram lugares em comum e discordaram do peso. Sem uma pessoa, não dá para
  dizer quem tem razão, e o registro diz isso.
- **D9. Nada do código privado vai para o repositório:** o registro tem descrição geral e somas SHA-256 dos arquivos locais.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Lista de obstáculos | `code-quality` | nasce em `references/readability.md` |
| Quanto código escrever | `lean-code` | already canonical; ganha uma condição e um link para a lista |
| Nomes em inglês | `code-locale` | already canonical; não é obstáculo de leitura aqui |
| Regras pessoais | `claude/global/personal-rules.md` | uma linha que aponta para a lista |

## Risks / Trade-offs

- Alguém usa a lista como veredito → ela diz no começo que não dá veredito, e a skill manda dizer que ninguém conferiu a leitura.
- O degrau 6 da escada, a regra do menor diff e a marca `shrink:` são cópia literal do texto de origem, que foi medido → a condição entra como frase à parte,
  registrada em `references/upstream.md`, e a skill diz que o número medido é de antes dela.
- A #476 conta com o agente → o texto dela precisa mudar, e isso fica para quem a conduz.

## Open Questions

- Se seguir a lista deixa o código mais fácil de ler para uma pessoa: ninguém mediu.
- Se o agente era rigoroso demais ou os leitores generosos demais: só a resposta de uma pessoa diria.
