#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -f .env ]]; then
  cp .env.example .env
  chmod 600 .env
fi
if ! rg -q '^POSTGRES_PASSWORD=' .env 2>/dev/null && ! grep -q '^POSTGRES_PASSWORD=' .env; then
  printf '\nPOSTGRES_PASSWORD=%s\n' "$(od -An -N24 -tx1 /dev/urandom | tr -d ' \n')" >> .env
fi
docker compose up --build -d
printf '\nKisanVaani: http://localhost:%s\nFirst startup downloads embedding and photo models. Transcription and the language model use Groq.\nCheck readiness: docker compose logs -f initialize\n' "$(awk -F= '$1=="APP_PORT" && $2 ~ /^[0-9]+$/ {port=$2} END {print port ? port : 8080}' .env)"
