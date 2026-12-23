#!/usr/bin/env bash
# Deploys the documentation on the current Kubernetes context, on the path /aide of the ingress.
#   NAMESPACE (citelibre), CITELIBRE_DOC_IMAGE (citelibre/doc:<VERSION>), INGRESS_CLASS (nginx)
# The cluster must be able to pull the image: push it to a registry, or load it (minikube image load).
set -euo pipefail
. "$(dirname "$0")/env.sh"
kubectl get namespace "$NAMESPACE" >/dev/null 2>&1 || fail "the namespace $NAMESPACE does not exist on the context $(kubectl config current-context)."
info "Deploying $CITELIBRE_DOC_IMAGE in $NAMESPACE, context $(kubectl config current-context)"
render | kubectl apply -n "$NAMESPACE" -f -
kubectl rollout status -n "$NAMESPACE" deployment/citelibre-doc --timeout=120s
