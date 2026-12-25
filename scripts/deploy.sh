#!/usr/bin/env bash
# Usage: scripts/deploy.sh <image>   (SERVICE_TYPE=ClusterIP for kind/minikube)
set -euo pipefail
IMAGE="${1:?image required}"
cd "$(dirname "$0")/.."

# Ingress controller (terminates TLS)
helm upgrade --install traefik traefik \
  --repo https://traefik.github.io/charts --version 43.2.0 \
  --namespace traefik --create-namespace \
  --set service.spec.type="${SERVICE_TYPE:-LoadBalancer}"
kubectl -n traefik rollout status deploy/traefik --timeout=180s

kubectl apply -f k8s/namespace.yaml

# Self-signed certificate, created once; the key never enters git
if ! kubectl -n wisecow get secret wisecow-tls >/dev/null 2>&1; then
  tmp="$(mktemp -d)"
  openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
    -keyout "$tmp/tls.key" -out "$tmp/tls.crt" \
    -subj "/CN=wisecow.local" -addext "subjectAltName=DNS:wisecow.local"
  kubectl -n wisecow create secret tls wisecow-tls --cert="$tmp/tls.crt" --key="$tmp/tls.key"
  rm -rf "$tmp"
fi

sed "s|image: .*|image: ${IMAGE}|" k8s/deployment.yaml | kubectl apply -f -
kubectl apply -f k8s/service.yaml -f k8s/ingress.yaml
kubectl -n wisecow rollout status deploy/wisecow --timeout=180s
