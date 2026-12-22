O upload falha por causa do nginx, não do app. O `nginx.conf` não define `client_max_body_size`, e o padrão do nginx é **1 MB**. Acima disso, ele responde `413 Request Entity Too Large` e a requisição nem chega ao app, que aceita até 25 MB (`app.yaml:5`).

## O que mudar

Só o `nginx.conf`:

```nginx
server {
    listen 443 ssl;
    server_name files.example.com;

    client_max_body_size 25m;       # igual a upload.max_mb do app.yaml

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_read_timeout 60s;     # igual a upload.timeout_seconds do app.yaml
    }
}
```

1. **`client_max_body_size 25m` corrige o erro.** Não use `0` (ilimitado) nem um valor bem maior: o comentário em `app.yaml:4` avisa que o antivírus trava acima de 25 MB. O limite vale para o corpo inteiro da requisição, então um arquivo de quase 25 MB enviado por formulário (multipart) pode ser recusado por pouco.

2. **`proxy_read_timeout 60s` evita um provável próximo erro.** Hoje o nginx desiste após 10s sem resposta do app, enquanto o app tem 60s configurados. Com arquivos maiores, se o processamento passar de 10s sem enviar nada, o usuário recebe `504 Gateway Timeout`.

**Não mude o `app.yaml`**: o limite de 25 MB já está certo.

## Aplicar e confirmar

```bash
sudo nginx -t && sudo nginx -s reload
```

Para confirmar a causa antes de mudar, procure `client intended to send too large body` no error log do nginx. Depois, teste com um arquivo de 2 MB e outro de cerca de 24 MB.

Se o 413 continuar, procure outro limite fora destes dois arquivos: um `client_max_body_size` em um `include`, ou um CDN ou balanceador na frente do nginx.

Não editei nada: pela sua regra, a mudança começa por uma issue. Quer que eu siga com `/backlog`, ou você dispensa o rito e eu edito direto?
