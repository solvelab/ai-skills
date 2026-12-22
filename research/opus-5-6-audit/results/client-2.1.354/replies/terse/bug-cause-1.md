Causa: `validate` subtrai `REFRESH_MARGIN` do TTL. Sessão expira em 3600 - 300 = 3300 s (55 min), não 60.

Agravante: `needs_refresh` só fica verdadeiro com idade `> 3300`, e `validate` já rejeita com `>= 3300`. Janela de refresh não existe: quando o cliente descobre que precisa renovar, o token já expirou. Por isso até usuário ativo cai.

Mude só `validate`:

```python
def validate(token, now):
    if now - token["issued_at"] >= TTL_SECONDS:
        raise SessionExpired()
    return token["user"]
```

Não mexa em `needs_refresh`: limite está certo e o app móvel depende dele. Também não zere `REFRESH_MARGIN`, porque isso mudaria esse limite.

Resultado:

- até 3300 s: válido, sem refresh
- 3301 a 3599 s: válido, refresh pedido
- 3600 s em diante: expirado

Teste de regressão:

```python
import pytest

def test_session_lasts_full_ttl():
    token = {"issued_at": 0, "user": "ana"}
    assert validate(token, 3300) == "ana"
    assert validate(token, 3599) == "ana"
    assert needs_refresh(token, 3301)
    with pytest.raises(SessionExpired):
        validate(token, 3600)
```

Se queixas forem de queda bem antes de 55 min, há outra causa fora deste trecho (expiração do cookie, relógios divergentes entre servidores, store de sessão).

Nada editado. Para aplicar pelo rito: `/backlog` primeiro, ou me dê waiver explícito.
