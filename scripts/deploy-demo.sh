#!/usr/bin/env bash
# Adds the documentation to a running CiteLibre demo: http://localhost/aide/
set -euo pipefail
. "$(dirname "$0")/env.sh"
docker network inspect citelibre-network >/dev/null 2>&1 || fail "the demo is not running: start it first (./citelibre.sh in the demo repository)."
need_image
docker compose up -d
for _ in $(seq 20); do
  if curl -sf -o /dev/null http://localhost/aide/; then info "Ready: http://localhost/aide/"; exit 0; fi
  sleep 1
done
fail "no answer on http://localhost/aide/, check: docker logs citelibre-doc"
