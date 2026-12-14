## ADDED Requirements

### Requirement: Game skills record the newest version they were checked against

Uma skill de jogo que fixa uma versão do projeto que descreve SHALL manter o pin como referência e, quando alguém conferir o exemplo
publicado contra uma versão mais nova, SHALL registrar com data o resultado dessa conferência: a versão, o ambiente em que rodou
(runtime, SDK, versões das ferramentas), o que compilou ou passou, o que não compilou ou falhou, e o que não foi conferido. As versões que
`fivem-nui-react` declara SHALL ser as em que as regras de build foram refeitas por último. Um comportamento que só um servidor de jogo real
responde SHALL ser dito como medido nesse servidor, com a versão dele, com o que foi substituído por não haver cliente de jogo e com o
que segue sem prova, e SHALL NOT ser coberto pela conferência de build.

#### Scenario: O pin continua a referência e o tag mais novo vira registro

- **WHEN** o exemplo de `assettoserver-plugin` é compilado contra um tag mais novo que o pin
- **THEN** a skill mantém o pin e a versão da imagem que roda, e acrescenta o tag novo, o TFM e o SDK usados e o que mudou na superfície
  que um plugin toca, com a data da prova

#### Scenario: Um passo de publicação que falha só em outro host aparece no registro

- **WHEN** o passo de publicação prescrito falha no tag mais novo por uma causa que o pin escondia
- **THEN** a skill diz a falha com a linha de erro, o que a evita e que a evitação foi medida, sem dá-la como defeito do tag novo

#### Scenario: As regras de build do NUI declaram a versão da última prova

- **WHEN** um leitor abre o bloco `Verified against` de `fivem-nui-react`
- **THEN** ele nomeia as versões do `vite` e do `terser` em que as regras de build valeram na última prova, com a data, e o que cada
  regra produziu

#### Scenario: Um critério que exige servidor real não é coberto por um build

- **WHEN** um item de backlog tem como critério o comportamento num servidor de jogo e só o build rodou
- **THEN** o change diz que esse critério segue sem prova e por quê, e o item não é dado como verificado

#### Scenario: A prova no servidor diz o que foi substituído

- **WHEN** o exemplo de `fivem-fallback` roda num servidor de jogo sem cliente
- **THEN** o bloco `Verified against` nomeia a versão do servidor, as chamadas trocadas por eventos locais e a metade que segue sem prova

#### Scenario: Um timeout atribuído ao runtime foi medido, não lido

- **WHEN** uma skill afirma que o runtime encerra uma chamada em um prazo fixo
- **THEN** a afirmação traz a medição de uma conexão sem atividade, e o exemplo da skill impõe o prazo por conta própria quando a medição
  mostra que o runtime não o impõe
