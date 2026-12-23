#!/usr/bin/env bash
# Removes the documentation from the demo. The applications are not touched.
set -euo pipefail
. "$(dirname "$0")/env.sh"
docker compose down
