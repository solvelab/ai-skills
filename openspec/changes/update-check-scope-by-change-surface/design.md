## Context

Lido em 2026-12-13 no commit `b4ebb4f`. O passo 11 do `execute-backlog` descobre as verificações do repositório e roda todas, e nenhuma
regra escolhe entre elas. A lista do `bug-hunter` vale para qualquer mudança. O agente dele percorre sempre as sete linhas de ataque.

## Goals / Non-Goals

**Goals:** a verificação ter o tamanho do que a mudança pode quebrar, com a escolha escrita e aprovada.

**Non-Goals:** remover a revisão adversarial ou algum teste; mudar o que os pipelines dos projetos rodam; instalar ferramenta que escolhe
testes; mexer nas seções obrigatórias do processo de um projeto.

## Decisions

- **D1 — O nível sai do alcance, não do tamanho.** Uma linha num contrato público é `full`; trezentas linhas isoladas podem ser `local`.
  Alternativa descartada: faixa por número de linhas, que erra justamente no caso perigoso.
- **D2 — Uma lista curta é sempre `full`, e a dúvida sobe o nível.** Subir não pede permissão; baixar pede. É a mesma assimetria do
  veredito de spec.
- **D3 — O nível é decidido no plano e conferido no diff.** O plano é estimativa. O diff que alcançou mais sobe o nível antes das
  validações.
- **D4 — Uma execução completa da suíte antes do merge, em todo nível.** O pipeline do pull request serve quando roda a suíte e o resultado
  foi lido. Senão, roda uma vez aqui, na versão final. É o que torna seguro o teste curto.
- **D5 — Depois de uma correção, só o que ela tocou.** A execução completa acontece na versão final, e por isso repetir tudo a cada correção
  não acrescenta prova.
- **D6 — Sem script e sem chave nova.** O nível é julgamento, escrito no plano. Um script que contasse linhas mediria a coisa errada.
- **D7 — O processo do projeto prevalece.** Uma verificação que o projeto torna obrigatória roda em qualquer nível.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Níveis, lista do `full`, escolha dos testes, execução completa | `execute-backlog` (`references/validation-matrix.md`) | nova regra; as outras skills apontam para ela |
| Profundidade da caça por nível | `bug-hunter` | nova regra; `execute-backlog` e `openspec-drivezone` apontam para ela |
| Conversa ou agente | `agent-delegation` | já é a casa; só link |
| Piso de um teste por lógica não trivial | `lean-code` | já é a casa; não muda em nenhum nível |

## Risks / Trade-offs

- [A mudança parece isolada e quebra algo longe] → execução completa antes do merge e lista do que é sempre `full`.
- [O nível vira desculpa] → razão e verificações de fora aparecem no plano e no pull request; só a pessoa baixa.
- [O pipeline não roda a suíte] → a execução completa é local.
- [O pipeline ainda corre quando o trabalho termina] → o relatório diz que o resultado não foi lido e que o merge espera por ele.
