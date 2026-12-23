#!/usr/bin/env bash
# Removes the documentation from the current Kubernetes context. The applications are not touched.
set -euo pipefail
. "$(dirname "$0")/env.sh"
info "Removing the documentation from $NAMESPACE, context $(kubectl config current-context)"
render | kubectl delete -n "$NAMESPACE" --ignore-not-found -f -
