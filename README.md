# Wisecow on Kubernetes

Wisecow containerised, deployed to Kubernetes with TLS, and shipped by GitHub Actions.

| Path | Purpose |
|---|---|
| `wisecow.sh` | Application (port 4499) |
| `Dockerfile` | Non-root image |
| `k8s/` | Namespace, Deployment, Service, Ingress (TLS) |
| `scripts/deploy.sh` | Installs Traefik, creates the TLS secret, deploys |
| `scripts/verify.sh` | HTTPS check with certificate validation |
| `.github/workflows/ci-cd.yaml` | Build, push to GHCR, deploy, verify |

## Run locally (Docker, kind, kubectl, helm)

    kind create cluster --name wisecow
    docker build -t wisecow:local .
    kind load docker-image wisecow:local --name wisecow
    SERVICE_TYPE=ClusterIP ./scripts/deploy.sh wisecow:local
    ./scripts/verify.sh

Browser: run `kubectl -n traefik port-forward svc/traefik 8443:443`, add
`127.0.0.1 wisecow.local` to your hosts file, open https://wisecow.local:8443
(a warning is expected with a self-signed certificate).

## CI/CD

Each push to `main` builds and pushes `ghcr.io/<owner>/<repo>:<sha>`, then deploys it.
By default the target is a temporary kind cluster inside the runner.
To deploy to a persistent cluster, add its kubeconfig as the `KUBE_CONFIG` repository
secret. The API server must be reachable from GitHub, and the GHCR package must be
public (or the cluster needs a pull secret).

## Problem Statement 2

System health monitor and application health checker: [problem-statement-2](problem-statement-2/).
