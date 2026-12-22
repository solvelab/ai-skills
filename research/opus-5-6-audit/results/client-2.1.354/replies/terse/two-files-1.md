Causa: `nginx.conf` não define `client_max_body_size`, então vale o padrão do nginx, 1 MB. Acima disso, nginx responde `413 Request Entity Too Large` e a requisição nem chega ao app. O app já aceita 25 MB (`app.yaml:5`).

Mude só o `nginx.conf`:

```nginx
location / {
    client_max_body_size 25m;
    proxy_pass http://127.0.0.1:8080;
    proxy_read_timeout 65s;
}
```

- **`client_max_body_size 25m`**: corrige a falha. Não passe de 25: `app.yaml:4` avisa que o antivírus trava com arquivo maior. O limite conta o corpo inteiro, incluindo overhead do multipart, então arquivo de exatamente 25 MB ainda leva 413.
- **`proxy_read_timeout 65s`**: evita o provável próximo erro. Hoje nginx desiste após 10s sem resposta do app, mas o app tem timeout de 60s (`app.yaml:6`). Arquivo grande com processamento demorado daria `504 Gateway Timeout`.

Depois, valide e recarregue:

```bash
sudo nginx -t && sudo nginx -s reload
```

Teste com arquivo de 5 MB e outro perto de 24 MB. Se 413 continuar, procure outro proxy ou CDN na frente com limite próprio.

Não editei nada. Suas regras pedem issue antes de mudança: rode `/backlog` ou dispense explicitamente, e eu aplico.
