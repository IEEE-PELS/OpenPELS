# Internal server deployment for the Xfly comparison app

This bundle runs the Xfly6S / Xfly8S / C3L comparison GUI as a Docker container on an ITPE internal web-server VM, following the pattern in `ITPE Web Server VM Hosting Setup`:

- one DNS alias per application;
- nginx as the web entry point on port 80/443;
- the app backend bound to localhost only;
- Docker Compose for runtime lifecycle;
- app code under `/opt/webapps/<app-name>`.

Example URL:

```text
http://xfly-compare.web-td.nvidia.com/
```

## Files

| File | Purpose |
|---|---|
| `docker-compose.yml` | Builds the root `Dockerfile` and runs the app on `127.0.0.1:8080`. |
| `xfly-compare.env.example` | Environment knobs for path and port. |
| `nginx-xfly-compare.conf` | nginx vhost config for `/etc/nginx/conf.d/xfly-compare.conf`. |
| `xfly-compare.service` | Optional systemd wrapper for Docker Compose. Assumes the repo lives at `/opt/webapps/openpels`. |

## ITPE VM request checklist

The PDF recommends a shared internal web-app VM similar to:

| Field | Recommended value |
|---|---|
| VM name | Example: `web-td.nvidia.com` |
| OS | Rocky 9 |
| VM size | `xlarge`, 12 CPU / 24 GB RAM |
| Enable Docker | Yes |
| Docker directory | `/dockerroot` |
| Docker directory size | 200 GB to start |
| Business service | Owning team/service |

## One-time VM setup

From the VM:

```sh
hostname
cat /etc/os-release
df -h
ip addr
```

Clone the app code into the recommended webapps layout:

```sh
sudo mkdir -p /opt/webapps /etc/openpels
cd /opt/webapps
sudo git clone <OPENPELS_GIT_URL> openpels
sudo chown -R "$USER":"$USER" /opt/webapps/openpels
cd /opt/webapps/openpels
sudo cp deploy/internal-server/xfly-compare.env.example /etc/openpels/xfly-compare.env
```

Edit `/etc/openpels/xfly-compare.env` if the internal server needs a different localhost port.

For the wiki's preferred one-alias-per-app model, leave `XFLY_GUI_BASE_PATH` empty.

## Create DNS alias

Use the ITSS DNS portal to create an alias/CNAME for the app.

Example:

| Field | Value |
|---|---|
| Alias/CNAME | `xfly-compare.web-td` |
| Hostname/FQDN | `web-td.nvidia.com` |
| Group Owner | Owning team DL |
| Justification | Internal ITPE web application hosting |
| Update Existing Record? | no |

Expected result:

```text
xfly-compare.web-td.nvidia.com -> web-td.nvidia.com
```

## Start with Docker Compose

```sh
cd /opt/webapps/openpels
docker compose --env-file /etc/openpels/xfly-compare.env \
  -f deploy/internal-server/docker-compose.yml \
  up -d --build
```

Check the local container endpoint:

```sh
curl -fsS http://127.0.0.1:8080/healthz
curl -fsS http://127.0.0.1:8080/ >/dev/null
```

## Mount through nginx

Copy the nginx vhost file and replace the `server_name` with the DNS alias created in ITSS:

```sh
sudo cp deploy/internal-server/nginx-xfly-compare.conf /etc/nginx/conf.d/xfly-compare.conf
sudo vi /etc/nginx/conf.d/xfly-compare.conf
```

The important pattern is:

```nginx
server {
    listen 80;
    server_name xfly-compare.web-td.nvidia.com;

    client_max_body_size 20m;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 3600s;
        proxy_send_timeout 3600s;
    }
}
```

Then validate and reload nginx:

```sh
sudo nginx -t
sudo systemctl reload nginx
```

Expected URL:

```text
http://xfly-compare.web-td.nvidia.com/
```

## Optional systemd management

If the hosting VM uses systemd for app lifecycle:

```sh
sudo cp deploy/internal-server/xfly-compare.service /etc/systemd/system/xfly-compare.service
sudo systemctl daemon-reload
sudo systemctl enable --now xfly-compare
```

Useful checks:

```sh
systemctl status xfly-compare
journalctl -u xfly-compare -n 100 --no-pager
docker compose --env-file /etc/openpels/xfly-compare.env \
  -f /opt/webapps/openpels/deploy/internal-server/docker-compose.yml \
  logs -f xfly-compare
```

## Updating the app

```sh
cd /opt/webapps/openpels
git pull
docker compose --env-file /etc/openpels/xfly-compare.env \
  -f deploy/internal-server/docker-compose.yml \
  up -d --build
```

## Verification

DNS:

```sh
nslookup xfly-compare.web-td.nvidia.com
```

Web app:

```sh
curl -fsS http://xfly-compare.web-td.nvidia.com/healthz
```

nginx:

```sh
systemctl status nginx
nginx -t
```

Listening ports:

```sh
ss -ltnp
```

Docker:

```sh
docker ps
docker compose --env-file /etc/openpels/xfly-compare.env \
  -f /opt/webapps/openpels/deploy/internal-server/docker-compose.yml \
  ps
```

## Security checklist

- The app container is published on `127.0.0.1` only, so users cannot bypass nginx.
- Keep any `.env` files out of served paths and use `chmod 600` for secrets if secrets are added later.
- The container runs as the non-root `appuser` defined by the root `Dockerfile`.
- Expose only the VM ports required by the hosting setup, typically SSH plus HTTP/HTTPS.
- Add the internal server's required authentication before broad internal use.
- Keep secrets server-side. Client-side JavaScript is inspectable by users.

## Notes

- The app has no built-in auth; keep it behind the internal server's access controls.
- Run artifacts are stored in the named Docker volume `openpels-xfly-compare_xfly_compare_output`.
- nginx timeouts are set to 3600 seconds to match the ITPE example and avoid cutting off longer NGSpice sweeps.
- If a shared path mount is required instead of an app-specific DNS alias, set `XFLY_GUI_BASE_PATH=/xfly-compare` and use nginx `location /xfly-compare/` with matching `proxy_pass`.
