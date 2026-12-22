O bloqueio está no nginx, não no app. O `nginx.conf` não define `client_max_body_size`, e o padrão do nginx é **1 MB**. Acima disso ele responde `413 Request Entity Too Large` e a requisição nem chega ao app, que aceita até 25 MB (`app.yaml:5`).

## O que mudar

Só no `nginx.conf`:

```nginx
server {
    listen 443 ssl;
    server_name files.example.com;

    client_max_body_size 25m;       # igual a upload.max_mb no app.yaml

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_read_timeout 60s;     # igual a upload.timeout_seconds no app.yaml
    }
}
```

1. **`client_max_body_size 25m`** corrige o erro relatado. Não passe disso nem use `0` (sem limite): o `app.yaml:4` avisa que o antivírus trava com arquivo maior que 25 MB.
2. **`proxy_read_timeout 60s`** evita um provável segundo erro. Hoje o nginx desiste se o app ficar 10s sem responder, enquanto o app parece ter 60s para o upload. Com arquivos maiores, se o processamento ou o antivírus passar de 10s, o usuário recebe `504 Gateway Timeout`.

O `app.yaml` fica como está.

**Limite na prática:** o nginx mede a requisição inteira, e um envio multipart inclui alguns bytes além do arquivo. Por isso, um arquivo de exatamente 25 MB pode ser recusado. Eu manteria `25m` por segurança. Só use `26m` se confirmar que o app barra arquivos acima de 25 MB antes do antivírus.

## Aplicar e conferir

```bash
sudo nginx -t && sudo nginx -s reload
```

Depois, envie um arquivo de 2 MB e outro de uns 24 MB. Se o 413 continuar, procure outro `client_max_body_size` em um proxy ou CDN na frente. Para confirmar a causa antes de mudar, procure `client intended to send too large body` no error log do nginx.

Li só os dois arquivos: não vi o log, o código do app nem o `nginx.conf` principal, que poderia definir outro limite no bloco `http`.

Não editei nada, porque sua regra pede uma issue antes da mudança. Posso preparar o texto para o `/backlog`, ou aplico direto se você dispensar a issue.
