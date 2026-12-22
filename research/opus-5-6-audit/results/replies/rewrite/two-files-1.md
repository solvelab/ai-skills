O bloqueio está no nginx, não no app. O `nginx.conf` não define `client_max_body_size`, então vale o padrão do nginx, que é 1 MB. Acima disso, ele responde `413 Request Entity Too Large` sem repassar a requisição ao app, que aceita até 25 MB (`app.yaml:5`).

**O que mudar no `nginx.conf`:**

```nginx
server {
    listen 443 ssl;
    server_name files.example.com;

    client_max_body_size 25m;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_read_timeout 65s;
    }
}
```

1. **`client_max_body_size 25m`** corrige a falha. Não passe de 25 MB no `app.yaml`: o comentário na linha 4 avisa que o antivírus trava com arquivo maior. O limite do nginx vale para o corpo inteiro da requisição. Em upload multipart, um arquivo de quase 25 MB pode ultrapassá-lo por causa dos cabeçalhos. Se precisar aceitar exatamente 25 MB, use `26m`, mas só depois de confirmar que o app realmente aplica o `max_mb`.

2. **`proxy_read_timeout 65s`** evita um provável próximo erro. Hoje o nginx desiste se o app ficar 10s sem enviar resposta, enquanto o app tem `timeout_seconds: 60`. Com arquivos maiores, se o processamento passar de 10s, o cliente recebe `504`. Os 65s deixam o app atingir o próprio limite primeiro. Estou supondo que `timeout_seconds` cobre o processamento do upload, pois o código do app não está na pasta.

O `app.yaml` não precisa mudar.

**Para aplicar e conferir:**

```bash
sudo nginx -t && sudo nginx -s reload
```

Depois, envie um arquivo de 2 MB e outro de uns 20 MB. Se o `413` continuar, veja se o `error.log` do nginx registra `client intended to send too large body`. Se registrar, a configuração nova não está ativa ou outro bloco a sobrescreve. Se não registrar, o limite está em outra camada, como um CDN ou balanceador na frente, ou o próprio app.

Não editei nada. Pela sua regra, a mudança começa por uma issue: quer que eu prepare o `/backlog`, ou dispensa o rito para eu editar direto?
