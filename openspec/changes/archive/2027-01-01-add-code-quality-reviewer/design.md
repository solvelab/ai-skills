## Context

Modelo julgando qualidade dá número instável, e sim ou não varia menos que nota (fontes na issue #475). Por isso o modelo responde
checagens e um script faz a conta.

## Goals / Non-Goals

**Goals:**
- Uma nota que se explica ponto por ponto, com arquivo e linha em cada perda.
- A mesma resposta às checagens dá sempre a mesma nota.

**Non-Goals:**
- Ser portão do fluxo (#476), corrigir código, caçar ataques (`bug-hunter`).

## Decisions

- **D1. Onze checagens, 100 pontos, tudo ou nada.** O peso segue uma regra só: o que sozinho deve reprovar vale 15; o que
  reprova acompanhado vale 10; o que é menor vale 5. Com o mínimo em 90, uma checagem de 15 reprova, uma de 10 passa sozinha, e
  duas de 5 passam.

  | Grupo | Checagem | Pontos |
  |---|---|---|
  | `reuse` | `reuse-project`: nada novo repete o que o projeto já tem | 15 |
  | `reuse` | `reuse-platform`: nada novo repete a linguagem, a plataforma ou uma biblioteca instalada | 10 |
  | `reuse` | `reuse-within`: a mudança não se repete | 5 |
  | `callers` | `callers-adapted`: todo usuário do que mudou continua funcionando | 15 |
  | `callers` | `callers-root`: a correção está onde todos passam | 5 |
  | `size` | `size-needed`: nada além do que foi pedido, sem camada de um uso só | 5 |
  | `size` | `size-leftovers`: sem código morto, comentado ou de depuração | 5 |
  | `conventions` | `conventions-stack`: usa a linguagem e o framework como eles exigem | 15 |
  | `conventions` | `conventions-project`: segue padrões, nomes e estrutura do projeto | 5 |
  | `safety` | `safety-errors`: erros tratados onde acontecem | 10 |
  | `safety` | `safety-check`: lógica que não é trivial deixa um teste | 10 |

- **D2. Cinco problemas graves, lista fechada:** `broken-caller`, `lost-data`, `open-door`, `wrong-at-runtime`,
  `diverging-copy`. Cada um exige o efeito: com qual entrada, o que acontece. Sem o efeito, é problema comum.
- **D3. O script confere a prova no que é mecânico.** Achado sem arquivo, linha, o que está errado ou o que fazer, com arquivo que
  não existe, ou linha além do fim, vira dúvida e não tira ponto. Em `reuse-project`, também sem o caminho do que já existe.
- **D4. "Não se aplica" não tira ponto; "não examinado" aparece ao lado da nota.** Grupo inteiro não examinado: sem nota.
- **D5. Grupo `workflow`.** O agente lê a skill e o script do próprio plugin, por `${CLAUDE_PLUGIN_ROOT}`, que o Claude Code troca
  pelo caminho no corpo de agentes de plugin. Quem vai chamá-lo na #476 está no mesmo plugin.
- **D6. Agente, pelos três testes.** Lê a mudança, quem a usa e o projeto inteiro em busca de repetição, para devolver uma página
  (peso); precisa da mudança e do pedido, não da conversa (separável); cada perda tem arquivo e linha (contrato).
- **D7. `Bash` declarado, só leitura no texto**, como nos outros agentes: sem ele não há `git diff` nem o script da nota.
- **D8. Linha antiga que a mudança faz falhar é problema da mudança.** "Já estava lá" vale só para o que falharia igual sem ela.
- **D9. Os pontos andam de 5 em 5, então nenhuma resposta dá 89 ou 91.** O selftest prova o limite em duas partes: a função que
  aprova recebe 89, 90 e 91; e respostas inteiras dão 85, 90 e 95.
- **D10. Cada sessão da prova roda em `bwrap`**, com a pasta dos projetos, as chaves, o login do `gh` e as conversas salvas cobertos por
  pastas vazias. Sem modelo, conferido: `git -C <clone original> log` responde `No such file or directory`, e `gh` está sem login.
- **D11. Cada leitura carrega o plugin `workflow` e o da stack do caso** (`backend` ou `frontend`), como quem usa de verdade. O
  especialista é o mesmo agente, com os mesmos plugins, mais um parágrafo que o declara especialista da linguagem e pede que
  percorra primeiro os erros típicos dela.
- **D12. Pontos e lista de graves ficam congelados no commit anterior à primeira sessão paga.**

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Lista de checagens, pontos, problemas graves | `code-quality` | nasce aqui |
| Reusar antes de escrever, tamanho, o teste mínimo | `lean-code` | link a partir de `code-quality` |
| Atacar código | `bug-hunter` | link a partir de `code-quality` |
| Testes de admissão, menor privilégio | `agent-delegation` | already canonical; razão em `docs/en/ARCHITECTURE.md` |
| Provar antes de afirmar | `verify-before-claiming` | link a partir do agente |
| Regras de cada stack | a skill de cada stack | lidas na hora, não copiadas |

## Risks / Trade-offs

- Nota exata com base errada → só prova tira ponto, e a estabilidade é medida.
- Dez achados na mesma checagem custam o mesmo que um → aceito; todos são listados, e o mínimo já reprova com um de 15.
- Não examinado não tira ponto, então uma leitura rasa pode passar → aparece ao lado da nota, e o grupo inteiro tira a nota.

## Open Questions

- Respondida em 2027-01-01: `${CLAUDE_PLUGIN_ROOT}` é trocado também quando o agente roda por `--agent` (sessão contra um servidor local, sem custo).
- Quanto custam `/simplify` e `/code-review` em sessão isolada: nunca medido, porque a comparação foi cortada pelo teto.
