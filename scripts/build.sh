#!/usr/bin/env bash
# Builds the image of the documentation.
set -euo pipefail
. "$(dirname "$0")/env.sh"
info "Building $CITELIBRE_DOC_IMAGE"
docker build -t "$CITELIBRE_DOC_IMAGE" .
