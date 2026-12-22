**Causa:** o `nginx.conf` não define `client_max_body_size`, então vale o padrão do nginx, que é 1 MB. Acima disso, o nginx responde `413 Request Entity Too Large` e a requisição nem chega ao app. O limite de 25 MB do `app.yaml:5` está correto, mas não tem efeito sobre o nginx.

**O que mudar, só no `nginx.conf`:**

```nginx
server {
    listen 443 ssl;
    server_name files.example.com;

    client_max_body_size 25m;       # igual ao upload.max_mb do app.yaml

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_read_timeout 60s;     # era 10s; igual ao upload.timeout_seconds
    }
}
```

- **`client_max_body_size 25m`** resolve a falha. Não passe disso nem use `0` (sem limite): o comentário em `app.yaml:4` avisa que o antivírus trava com arquivo maior que 25 MB. O limite do nginx vale para o corpo inteiro da requisição, então, em upload multipart, um arquivo de exatamente 25 MB será recusado por pouco.
- **`proxy_read_timeout 60s`** evita um provável segundo problema. Hoje o nginx desiste se o app ficar 10s sem enviar nada, enquanto o app aparentemente se permite 60s. Com arquivos maiores, a verificação do antivírus pode passar de 10s e gerar `504`.

**Para aplicar:** `nginx -t && nginx -s reload`

**Para confirmar:** o log de erros do nginx deve mostrar `client intended to send too large body` nas falhas atuais. Depois do reload, teste um arquivo de 2 MB e outro de cerca de 24 MB.

Cheguei a isso só pelos dois arquivos, sem ver logs nem o `nginx.conf` principal. Se o erro continuar, procure outro `client_max_body_size` com `nginx -T | grep client_max_body_size` ou um limite em algum proxy ou CDN na frente.

Não alterei nada. Pelo seu rito, a mudança começa por uma issue: rode `/backlog` com esse resumo ou me dispense dele explicitamente, e eu edito o arquivo.
