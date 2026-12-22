Causa: `validate` desconta `REFRESH_MARGIN` do TTL. Sessão expira em 3600 - 300 = 3300 s (55 min), não 60.

Pior: `needs_refresh` só vira verdadeiro com idade `> 3300`, e `validate` já rejeita em `>= 3300`. Janela de renovação não existe: quando o cliente descobre que precisa renovar, a sessão já morreu.

Mude só `validate`:

```python
def validate(token, now):
    if now - token["issued_at"] >= TTL_SECONDS:
        raise SessionExpired()
    return token["user"]
```

`needs_refresh` fica intacto, app móvel não é afetado. Margem passa a funcionar: renovação entre 55 e 60 min, expiração em 60.

Testes de borda para `validate`:

- idade 3300: aceita (hoje falha)
- idade 3599: aceita
- idade 3600: `SessionExpired`

Verifique também, fora do trecho:

- `exp` do JWT, `max_age` do cookie ou TTL no Redis, se existirem: valor menor que 3600 ainda desloga antes.
- 60 min contam desde `issued_at`, não desde a última atividade. Usuário ativo cai aos 60 min se o cliente não renovar e receber token com `issued_at` novo.

Não editei nada; analisei só o trecho colado. Pelo rito, correção começa em `/backlog`. Quer que eu abra o item, ou dispensa explicitamente?
