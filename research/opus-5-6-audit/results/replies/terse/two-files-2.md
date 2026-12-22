Causa: `nginx.conf` não define `client_max_body_size`, então vale o default do nginx, 1 MB. Acima disso, nginx responde `413 Request Entity Too Large` e a requisição nem chega ao app, que aceita até 25 MB (`app.yaml:5`).

Mudança em `nginx.conf`:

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

- **`client_max_body_size 25m`**: resolve o erro. Não passar de 25: `app.yaml:4` avisa que o antivírus trava com arquivo maior. O limite conta o corpo inteiro, então arquivo de exatos 25 MB em multipart ainda leva 413.
- **`proxy_read_timeout 60s`**: não causa o erro atual, mas é o próximo provável. Hoje nginx desiste após 10s sem resposta do app, que tem `timeout_seconds: 60`. Arquivo grande com processamento demorado daria `504`.

`app.yaml` fica como está.

Aplicar:

```bash
sudo nginx -t && sudo nginx -s reload
```

Confirmar: enviar arquivo de 5 MB. Se 413 continuar, procurar outro proxy ou CDN na frente, ou `client_max_body_size` em outro arquivo incluído; só vi estes dois.

Não editei nada. Pela regra do repo, mudança começa com issue: rodo `/backlog`, ou você dispensa e edito direto?
