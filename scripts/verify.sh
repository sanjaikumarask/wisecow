#!/usr/bin/env bash
# Checks HTTPS end to end through the ingress, validating the certificate
set -euo pipefail
crt="$(mktemp)"
kubectl -n wisecow get secret wisecow-tls -o jsonpath='{.data.tls\.crt}' | base64 -d > "$crt"
kubectl -n traefik port-forward svc/traefik 8443:443 >/dev/null &
pf=$!
trap 'kill $pf; rm -f "$crt"' EXIT
sleep 3
curl --fail --show-error --silent --retry 10 --retry-delay 3 --retry-all-errors \
  --cacert "$crt" --resolve wisecow.local:8443:127.0.0.1 https://wisecow.local:8443/
