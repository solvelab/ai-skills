# Change: Nomear a sessão pela issue em execução

## Why

Cada issue roda em uma sessão própria e a barra lateral mostra muitas. Para saber qual é qual, a pessoa renomeia cada sessão à mão, logo depois de
escolher a issue, e os nomes saem diferentes: `AI-SKILLS-Issue-341`, `Ai-Skills-Issue-328` e `ai-skills-issue-332` são o mesmo projeto.

## What Changes

- `execute-backlog`, passo 4 (*Card to Ready*): quando a issue está confirmada como executável, a conversa dá à sessão o nome
  `<pasta>-issue-<número>`. A pasta é a de abertura da sessão, escrita como está no disco; o número é o da issue em execução, ou o da parte.
- O app troca sozinho um nome que ele gerou e pergunta à pessoa antes de trocar um que ela escreveu. Se ela recusa, o nome fica e a execução diz
  isso em uma linha com `/rename`. A skill não inventa um campo "gerado": a leitura da sessão traz título e pasta de abertura, e só.
- A skill descreve o que a ferramenta faz e como achá-la, porque o nome dela é do app. Uma chamada, sem nova tentativa e sem pergunta.
- Sem a ferramenta, ou se ela falhar ou for recusada, uma linha com `/rename <nome>` e a execução segue.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: o requisito "Backlog execution skill" ganha o parágrafo do nome da sessão e quatro cenários.

## Impact

- Skill `execute-backlog`: `SKILL.md` (passo 4 e versão) e as cópias geradas por `./generate.sh`. Nenhum script e nenhuma chave de configuração.
- Nenhuma skill entra, sai ou muda de nome.
