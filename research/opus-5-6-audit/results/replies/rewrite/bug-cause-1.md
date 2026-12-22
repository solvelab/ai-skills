A causa está em `validate`: ele desconta a margem de renovação do prazo de expiração. A sessão morre em 3600 − 300 = 3300 s, ou seja, aos **55 minutos** em vez de 60.

Isso também anula a renovação antecipada. `needs_refresh` só retorna verdadeiro depois de 3300 s, quando `validate` já rejeita o token. A janela de 5 minutos para renovar não existe na prática, então até usuários ativos podem ser deslogados, se a renovação exigir um token ainda válido.

Mude só a condição de `validate`:

```python
def validate(token, now):
    if now - token["issued_at"] >= TTL_SECONDS:
        raise SessionExpired()
    return token["user"]
```

Não mexa em `needs_refresh`, nem em `REFRESH_MARGIN`: o limite dele está correto e o app móvel depende dele. Com a correção:

| Idade do token | `needs_refresh` | `validate` |
|---|---|---|
| até 3300 s | não | aceita |
| 3301 a 3599 s | sim | aceita |
| 3600 s ou mais | sim | rejeita |

Teste os limites de `validate`: 3300 e 3599 s devem ser aceitos, e 3600 s deve ser rejeitado. O caso de 3300 s falha no código atual, então serve como teste de regressão.

Se ainda houver reclamações de queda **antes dos 55 minutos**, a causa é outra, porque este código não expira nada antes disso, desde que `now` e `issued_at` estejam em segundos e com relógios sincronizados.

Pelo seu rito, a correção começa com uma issue. Posso preparar o texto para o `/backlog`, ou você dispensa explicitamente e me diz em qual arquivo está o código.
