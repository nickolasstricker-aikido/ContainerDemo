# ContainerDemo: intentionally vulnerable image for Aikido demos

> ⚠️ Deliberately insecure. Run only on localhost (it binds to 127.0.0.1). Never deploy it publicly.

## What Aikido should find
| Scanner | Planted issue |
|---|---|
| SCA / Container | Flask 2.0.1, Werkzeug 2.0.1, Jinja2 3.0.1, requests 2.19.1, urllib3 1.23, Pillow 8.3.2, PyYAML 5.3.1 + full `python:3.11-bullseye` OS packages |
| Secrets | AWS example keys in `app.py` and the Dockerfile `ENV` |
| SAST | SQLi `/invoices`, command injection `/ping`, path traversal `/files`, `debug=True` |
| IaC / Dockerfile | runs as root, `chmod 777 /data`, port 22 exposed, secret in ENV, non-slim base |

## Runbook
```bash
docker login                                   # browser device-code flow
make push DOCKERHUB_USER=<you>                 # buildx linux/amd64 + push to Docker Hub
make run  DOCKERHUB_USER=<you>                 # run locally on http://localhost:8000
make test                                      # smoke test
```

## Demo payloads
- SQLi: `curl "localhost:8000/invoices?customer='%20OR%20'1'='1"`
- Command injection: `curl "localhost:8000/ping?host=127.0.0.1;id"`
- Path traversal: `curl "localhost:8000/files?name=../etc/passwd"`

## Connect to Aikido
1. Docker Hub → Account settings → Personal access tokens → **Read-only** token.
2. Aikido → Containers → Connect registry → Docker Hub → namespace, username, token.
3. Select `aikido-container-demo` → link it to the code repo (if pushed to GitHub) for dedupe → scan.
4. Optional: push this folder to GitHub and connect the repo for SAST, secrets and IaC findings.
