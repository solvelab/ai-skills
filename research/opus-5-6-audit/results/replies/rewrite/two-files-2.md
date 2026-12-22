O bloqueio vem do nginx, não da aplicação. O `nginx.conf` não define `client_max_body_size`, então vale o padrão de 1 MB. Acima disso, o nginx responde `413 Request Entity Too Large` e a requisição nem chega à aplicação, que aceita até 25 MB (`app.yaml:5`).

Mude o `nginx.conf` para:

```nginx
server {
    listen 443 ssl;
    server_name files.example.com;

    client_max_body_size 26m;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_read_timeout 65s;
    }
}
```

- **`client_max_body_size 26m`**: resolve a falha. O 1 MB extra existe porque o limite do nginx vale para o corpo inteiro da requisição, e um upload multipart é um pouco maior que o arquivo. Com `25m`, um arquivo de exatamente 25 MB seria recusado.
- **`proxy_read_timeout 65s`**: evita um provável próximo erro. Hoje o nginx desiste após 10 s sem resposta da aplicação, que tem `timeout_seconds: 60` (`app.yaml:6`). Se o processamento ou o antivírus passar de 10 s, o cliente recebe `504`. Com 65 s, a aplicação expira primeiro.

**Não mude o `app.yaml`**: o comentário na linha 4 avisa que o antivírus trava com arquivo acima de 25 MB. Como o nginx passará a aceitar um pouco mais que isso, quem protege o antivírus é o `max_mb: 25`. O código da aplicação não está nesta pasta, então não verifiquei se ela recusa o arquivo antes de passá-lo ao antivírus. Teste isso com um arquivo de 25,5 MB.

Para aplicar:

```bash
sudo nginx -t && sudo nginx -s reload
```

Depois, envie um arquivo de 2 MB e um de 25 MB. Se o `413` continuar, confira no log de erro do nginx se aparece `client intended to send too large body`. Se não aparecer, o limite está em outra camada na frente dele, como um CDN ou balanceador.

Não editei nada. Se quiser que eu aplique, pela sua regra isso começa com `/backlog`, ou você me dispensa disso explicitamente.
