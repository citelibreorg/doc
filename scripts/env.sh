# Shared by the scripts. Override with environment variables.
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
VERSION=${VERSION:-$(cat VERSION)}
export CITELIBRE_DOC_IMAGE=${CITELIBRE_DOC_IMAGE:-citelibre/doc:$VERSION}
NAMESPACE=${NAMESPACE:-citelibre}
INGRESS_CLASS=${INGRESS_CLASS:-nginx}

info() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
fail() { printf '\033[1;31mError:\033[0m %s\n' "$*" >&2; exit 1; }

need_image() {
  docker image inspect "$CITELIBRE_DOC_IMAGE" >/dev/null 2>&1 || ./scripts/build.sh
}

# The Kubernetes descriptors with the image and the ingress class of this deployment
render() {
  kubectl kustomize kubernetes | sed -e "s#image: citelibre/doc\$#image: $CITELIBRE_DOC_IMAGE#" -e "s#ingressClassName: nginx\$#ingressClassName: $INGRESS_CLASS#"
}
