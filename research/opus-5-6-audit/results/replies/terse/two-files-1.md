Causa: `nginx.conf` não define `client_max_body_size`, e o padrão do nginx é 1 MB. Acima disso, nginx responde `413 Request Entity Too Large` e a requisição nem chega ao app. O app já aceita 25 MB (`app.yaml:5`).

Mudança, no `nginx.conf`:

```nginx
server {
    listen 443 ssl;
    server_name files.example.com;

    client_max_body_size 25m;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_read_timeout 60s;
    }
}
```

- **`client_max_body_size 25m`**: resolve a falha. Não passar de 25: `app.yaml:4` avisa que antivírus trava com arquivo maior. Limite vale para o corpo inteiro, com overhead de multipart, então arquivo de quase 25 MB ainda pode dar 413.
- **`proxy_read_timeout 60s`**: não causa a falha de 1 MB, mas é o próximo risco. Hoje nginx desiste após 10s sem resposta do app, que tem `timeout_seconds: 60`. Se processamento ou antivírus passar de 10s, dá `504`.

`app.yaml` fica como está.

Aplicar:

```bash
sudo nginx -t && sudo nginx -s reload
```

Confirmar causa: erro atual deve ser 413, com `client intended to send too large body` no error log do nginx. Se for outro código, há outro limite no caminho (CDN, load balancer ou `client_max_body_size` no `http {}` do nginx principal, que não está nesta pasta).

Não editei nada: pela regra do repo, mudança começa por `/backlog`. Abro a issue ou você dispensa o rito e eu edito direto?
