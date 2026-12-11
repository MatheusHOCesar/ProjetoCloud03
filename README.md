# Helpdesk de TI — Projeto 3 (Kubernetes + CI/CD)

Migração do sistema de Helpdesk de TI (Flask + MySQL + NGINX) para containers orquestrados no **Minikube**, com balanceamento via **NGINX Ingress Controller** e pipeline automatizado de testes no **GitHub Actions**.

## Arquitetura no Kubernetes (Minikube)
- **Frontend:** Deployment com **3 Pods** (NGINX servindo `index.html` com header `X-Served-By` para validação de balanceamento).
- **Ingress:** NGINX Ingress Controller roteando `/` para `frontend-service` e `/api` para `backend-service`.
- **Backend:** Deployment com **1 Pod** (API Python/Flask na porta `5000`).
- **Banco de Dados:** Deployment com **1 Pod** (MySQL 8.0, banco `helpdesck_db`).

## Integrantes e Responsabilidades
- **Mike (`feat/backend-unit`):** Backend Flask, manifestos K8s de MySQL/Backend e 7 testes unitários.
- **Johnny (`feat/frontend-k8s-integration`):** Frontend NGINX, manifestos K8s (3 Pods + Ingress) e 3 testes de integração.
- **Kafer (`feat/ci-e2e`):** `docker-compose.test.yml`, 2 testes E2E (Playwright), workflow `.github/workflows/ci.yml` e documentação.

## Como subir no Minikube

```bash
minikube start
minikube addons enable ingress

eval $(minikube docker-env)
docker build -t helpdesk-backend:latest ./backend
docker build -t helpdesk-frontend:latest ./frontend

kubectl apply -f k8s/mysql.yaml
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/frontend.yaml
kubectl apply -f k8s/ingress.yaml

kubectl get pods
kubectl get ingress