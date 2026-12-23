#!/usr/bin/env bash
# Shows the pages of this folder on http://localhost:8097/aide/ (Ctrl+C to stop). A changed page only needs a reload.
set -euo pipefail
. "$(dirname "$0")/env.sh"
PORT=${PORT:-8097}
need_image
info "http://localhost:$PORT/aide/ (Ctrl+C to stop)"
docker run --rm -p "127.0.0.1:$PORT:8080" -v "$PWD/site:/usr/share/nginx/html:ro" "$CITELIBRE_DOC_IMAGE"
