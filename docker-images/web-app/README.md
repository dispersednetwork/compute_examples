# HTTP web server

Caddy serves authenticated HTTPS on port `8888` and proxies to Python on `127.0.0.1:8000`.
From this directory, run:

```sh
docker build --platform linux/amd64 -t compute-web .
TOKEN=$(openssl rand -hex 32)
export CONTAINER_ACCESS_TOKEN="$TOKEN"
docker run -d --rm --name compute-web --platform linux/amd64 \
  -p 127.0.0.1:8888:8888 -e CONTAINER_ACCESS_TOKEN compute-web
```

Test Bearer and Basic authentication with the local self-signed certificate:

```sh
printf 'header = "Authorization: Bearer %s"\n' "$TOKEN" | curl -fk -K - https://localhost:8888/
printf 'user = "dispersed:%s"\n' "$TOKEN" | curl -fk -K - https://localhost:8888/health
docker stop compute-web
```

`/health` returns `{"status":"ok"}`. For a static-only site, extend
`dispersednetwork/basic-auth:v1` and `COPY` your files into `/opt/basic-auth/public/`;
the inherited command serves them without a custom `start.sh`.
