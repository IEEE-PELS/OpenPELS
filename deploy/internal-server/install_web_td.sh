#!/usr/bin/env bash
set -euo pipefail

APP_ROOT="${APP_ROOT:-/opt/webapps/openpels}"
ENV_FILE="${ENV_FILE:-/etc/openpels/xfly-compare.env}"
NGINX_CONF="${NGINX_CONF:-/etc/nginx/conf.d/xfly-compare.conf}"
SERVER_NAME="${SERVER_NAME:-web-td.nvidia.com}"
APP_PORT="${APP_PORT:-8080}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

if ! command -v docker >/dev/null 2>&1; then
  echo "docker is required. Recreate or update the ITPE VM with Docker enabled." >&2
  exit 1
fi

if docker compose version >/dev/null 2>&1; then
  COMPOSE=(docker compose)
elif command -v docker-compose >/dev/null 2>&1; then
  COMPOSE=(docker-compose)
else
  echo "docker compose is required." >&2
  exit 1
fi

if [[ "${SRC_ROOT}" != "${APP_ROOT}" ]]; then
  sudo mkdir -p "${APP_ROOT}"
  tar -C "${SRC_ROOT}" \
    --exclude='./.git' \
    --exclude='./output' \
    --exclude='./tmp' \
    -cf - \
    Dockerfile \
    requirements-xfly-compare.txt \
    deploy/internal-server \
    library/ngspice/studies/xfly6s_xfly8s_c3l_scaled_comparison \
    | sudo tar -C "${APP_ROOT}" -xf -
  sudo chown -R "${USER}:${USER}" "${APP_ROOT}"
fi

sudo mkdir -p "$(dirname "${ENV_FILE}")"
if [[ ! -f "${ENV_FILE}" ]]; then
  sudo install -m 600 "${APP_ROOT}/deploy/internal-server/xfly-compare.env.example" "${ENV_FILE}"
fi

"${COMPOSE[@]}" \
  --env-file "${ENV_FILE}" \
  -f "${APP_ROOT}/deploy/internal-server/docker-compose.yml" \
  up -d --build

if ! command -v nginx >/dev/null 2>&1; then
  if command -v dnf >/dev/null 2>&1; then
    sudo dnf install -y nginx
  elif command -v yum >/dev/null 2>&1; then
    sudo yum install -y nginx
  else
    echo "nginx is not installed and no dnf/yum package manager was found." >&2
    exit 1
  fi
fi

tmp_conf="$(mktemp)"
cat >"${tmp_conf}" <<EOF
server {
    listen 80;
    server_name ${SERVER_NAME};

    client_max_body_size 20m;

    location / {
        proxy_pass http://127.0.0.1:${APP_PORT};
        proxy_http_version 1.1;

        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;

        proxy_read_timeout 3600s;
        proxy_send_timeout 3600s;
    }
}
EOF
sudo install -m 644 "${tmp_conf}" "${NGINX_CONF}"
rm -f "${tmp_conf}"

sudo nginx -t
sudo systemctl enable --now nginx
sudo systemctl reload nginx

curl -fsS "http://127.0.0.1:${APP_PORT}/healthz" >/dev/null
curl -fsS -H "Host: ${SERVER_NAME%% *}" "http://127.0.0.1/healthz" >/dev/null

echo "Xfly comparison GUI is running."
echo "Container health: http://127.0.0.1:${APP_PORT}/healthz"
echo "Nginx URL: http://${SERVER_NAME%% *}/"
