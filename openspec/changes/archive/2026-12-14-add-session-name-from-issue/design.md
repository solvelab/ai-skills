## Context

Lido em 2026-12-14 no commit `9684561` da `master` (3.20.0). O passo 4 é o primeiro momento em que a issue está confirmada, depois da
conferência de completude e dos bloqueios; toda issue executada numa sessão passa por ele.

## Goals / Non-Goals

**Goals:** a sessão que executa uma issue chama-se `<pasta>-issue-<número>` sem a pessoa fazer nada.

**Non-Goals:** renomear sessões que só criam itens ou que já terminaram; escolher a issue; configurar o padrão do nome; arquivar, agrupar ou fixar
sessões.

## Decisions

- **D1 — Um parágrafo no passo 4, sem script e sem chave (TR1).** O rito já tem o passo certo; o nome é uma chamada de ferramenta da conversa.
- **D2 — A skill descreve a ferramenta e como achá-la, sem prometer o nome dela.** O nome pertence ao app e pode mudar. O texto diz o que ela
  faz (troca o título da sessão; outra lê o título, se foi gerado e a pasta) e que se acha pela busca de ferramentas. Os nomes de hoje aparecem
  só como exemplo datado.
- **D3 — A conversa renomeia, nunca um agente.** Um subagente não renomeia a sessão em que roda.
- **D4 — A pasta é a da sessão, não o repositório nem um worktree.** Numa pasta com vários repositórios o nome continua sendo a pasta.
- **D5 — A execução reconhece quem escreveu o nome, pela marca do registro.** A leitura da sessão (`get_session`, `list_sessions`, lidas em
  2026-12-14, 21 sessões) traz `title`, `cwd`, `originCwd` e `label`; a pasta de abertura é `originCwd`, pois `cwd` pode mudar. O `label`
  marca a origem do título: `(auto-generated title)` para o app, `(title set by an agent)` para um agente, e nada para a pessoa. O app não
  conhece o nosso padrão; quem o reconhece é a execução. Regra: marca de gerado, ou título já no padrão sem diferenciar caixa, renomeia com uma
  chamada; qualquer outro nome fica, sem chamada, com uma linha; marca ausente ou ilegível vale como nome da pessoa. Nome já certo: sem chamada.
  Um nome no padrão escrito pela pessoa pode fazer o app pedir aprovação; recusa, falha ou ferramenta ausente dão a linha `/rename`.
  A primeira versão desta change dizia que o app decidia e que não havia campo; estava errada, e a simulação em uma sessão real mostrou que
  um nome da pessoa era trocado.
- **D6 — Falha nunca para a execução.** Uma chamada, sem nova tentativa e sem pergunta da skill; sem a ferramenta, falha ou recusa da pessoa, uma linha com
  `/rename <nome>`.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Nome da sessão ao mover o card para Ready | `execute-backlog` (`SKILL.md`, passo 4) | regra nova, um parágrafo |
| `/rename` como jeito de nomear a sessão no terminal | `claude-statusline` (`references/fields.md`) | já é a casa; só consulta |

## Risks / Trade-offs

- [O app muda ou remove a ferramenta] → o texto descreve o que ela faz; sem ela, a linha `/rename` e a execução segue.
- [O nome da pessoa se perde] → um nome fora do padrão nunca é trocado.
- [Duas sessões com o mesmo nome, em repositórios da mesma pasta com o mesmo número] → aceito: uma sessão por issue, e a conversa mostra qual é.
