#!/usr/bin/env bash
set -euo pipefail

BLACKBOX_HOST="${BLACKBOX_HOST:-localhost}"
BLACKBOX_PORT="${BLACKBOX_PORT:-9115}"
HEALTH_URL="http://${BLACKBOX_HOST}:${BLACKBOX_PORT}/-/healthy"

echo "[*] Probing Blackbox Exporter health endpoint at ${HEALTH_URL}..."
STATUS_CODE=$(curl -s -o /dev/null -w "%{http_code}" "${HEALTH_URL}" || true)

if [ "${STATUS_CODE}" -eq 200 ]; then
  echo "[OK] Blackbox Exporter daemon is healthy and ready for synthetic probing."
  exit 0
else
  echo "[ERROR] Blackbox Exporter healthcheck failed with HTTP status ${STATUS_CODE}."
  exit 1
fi
