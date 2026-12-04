# 09. Django Deployment Playbook (GCP and Azure)

Reference stack: Django/DRF + Gunicorn, PostgreSQL, Redis, Celery worker/beat, static/media in object storage, secrets in a secret store, Docker image. This is the template for the real project you'll deploy later.

Verify every flag with `--help`; these are illustrative.

## 0. Shared prep
- Dockerfile: non-root user, `gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000}`, `collectstatic` at build or use object storage, healthcheck endpoint.
- 12-factor config: `DATABASE_URL`, `REDIS_URL`, `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` (set to the full https URL; frequent cause of 403 after deploy).
- `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")` because both platforms terminate TLS in front of your container.
- Static files: WhiteNoise for simple setups, or `django-storages` to GCS/Blob plus CDN.
- Migrations: run as a one-off job (Cloud Run job / Container Apps job), not at container start with many replicas.

## 1. GCP path: Cloud Run + Cloud SQL + Memorystore + Secret Manager

Architecture: `Client -> Cloud Run (web) -> Cloud SQL (private IP / socket)`; Redis via Memorystore (needs VPC access); secrets from Secret Manager; image in Artifact Registry; Cloud Build for CI.

Steps:
```
gcloud auth login
gcloud config set project PROJECT_ID
gcloud services enable run.googleapis.com artifactregistry.googleapis.com \
  sqladmin.googleapis.com secretmanager.googleapis.com cloudbuild.googleapis.com

# Registry + build
gcloud artifacts repositories create app --repository-format=docker --location=asia-south1
gcloud builds submit --tag asia-south1-docker.pkg.dev/PROJECT_ID/app/web:v1 .

# Database (check current tier/edition flags with --help)
gcloud sql instances create pg1 --database-version=POSTGRES_16 --region=asia-south1 --tier=db-custom-1-3840
gcloud sql databases create appdb --instance=pg1
gcloud sql users create appuser --instance=pg1 --password="$(openssl rand -base64 24)"

# Secrets
printf '%s' "$DB_PASSWORD" | gcloud secrets create DB_PASSWORD --data-file=-
gcloud iam service-accounts create web-sa
gcloud secrets add-iam-policy-binding DB_PASSWORD \
  --member="serviceAccount:web-sa@PROJECT_ID.iam.gserviceaccount.com" --role="roles/secretmanager.secretAccessor"
gcloud projects add-iam-policy-binding PROJECT_ID \
  --member="serviceAccount:web-sa@PROJECT_ID.iam.gserviceaccount.com" --role="roles/cloudsql.client"

# Deploy
gcloud run deploy web \
  --image asia-south1-docker.pkg.dev/PROJECT_ID/app/web:v1 \
  --region asia-south1 --service-account web-sa@PROJECT_ID.iam.gserviceaccount.com \
  --add-cloudsql-instances PROJECT_ID:asia-south1:pg1 \
  --set-env-vars DJANGO_SETTINGS_MODULE=config.settings.prod \
  --set-secrets DB_PASSWORD=DB_PASSWORD:latest \
  --allow-unauthenticated

# Migrations as a job
gcloud run jobs create migrate --image ... --command python --args manage.py,migrate ... 
gcloud run jobs execute migrate --wait
```
Django DB setting with Cloud SQL socket: `HOST = "/cloudsql/PROJECT_ID:asia-south1:pg1"`.

Celery on GCP options (pick one): small Compute Engine VM or GKE for workers; Cloud Run service with min instances and CPU always allocated for workers (needs an HTTP health endpoint); Cloud Run worker pools if available; or replace Celery tasks with Cloud Tasks / Pub/Sub push to HTTP endpoints. Redis: Memorystore is private-IP only, so Cloud Run needs VPC egress.

## 2. Azure path: Container Apps + Postgres Flexible Server + Key Vault + ACR

Architecture: `Client -> Container Apps (web) -> Postgres Flexible Server`; separate Container App for Celery workers (KEDA scale rule); Redis (Azure Cache for Redis / Managed Redis); Key Vault for secrets; ACR for images; Log Analytics for logs.

Steps:
```
az login
az account set --subscription SUB_ID
az group create -n rg-app -l centralindia
az provider register --namespace Microsoft.App
az provider register --namespace Microsoft.OperationalInsights

# Registry + build in cloud
az acr create -g rg-app -n myuniqueacr --sku Basic
az acr build -r myuniqueacr -t web:v1 .

# Database
az postgres flexible-server create -g rg-app -n my-unique-pg -l centralindia \
  --tier Burstable --sku-name Standard_B1ms --version 16 \
  --admin-user pgadmin --admin-password "$PG_PASSWORD" --public-access None
az postgres flexible-server db create -g rg-app -s my-unique-pg -d appdb

# Secrets
az keyvault create -g rg-app -n my-unique-kv -l centralindia --enable-rbac-authorization true
az keyvault secret set --vault-name my-unique-kv -n DB-PASSWORD --value "$PG_PASSWORD"

# Container Apps
az containerapp env create -g rg-app -n env1 -l centralindia
az containerapp create -g rg-app -n web --environment env1 \
  --image myuniqueacr.azurecr.io/web:v1 --registry-server myuniqueacr.azurecr.io \
  --registry-identity system --target-port 8000 --ingress external \
  --user-assigned ... # or system-assigned identity; grant it AcrPull and Key Vault Secrets User
```
Then add secrets referencing Key Vault and env vars. Use `az containerapp secret set` and `--secrets name=keyvaultref:URL,identityref:ID` (check the current syntax in docs). Celery worker: a second Container App, no ingress, with a custom KEDA scale rule on the Redis list length (or queue length for Service Bus).

Networking choices for Postgres: for production, use private access (VNet-integrated environment + delegated subnet) or a private endpoint. For a quick lab, use public access with firewall rule for the Container Apps outbound IPs; do not leave it open.

Alternative: **App Service** for web (simpler), and a WebJob / second App Service for Celery.

## 3. Side-by-side summary
| Concern | GCP | Azure |
|---|---|---|
| Web hosting | Cloud Run service | Container Apps (or App Service) |
| Worker | VM/GKE or Cloud Run (min instances) / Cloud Tasks | Container App with KEDA scaler |
| Migrations | Cloud Run job | Container Apps job |
| DB | Cloud SQL (socket via built-in connector) | Flexible Server (VNet/private endpoint) |
| Secrets | Secret Manager to env/volume | Key Vault ref via managed identity |
| Registry | Artifact Registry | ACR |
| CI auth | Workload Identity Federation | Federated credential (OIDC) |
| Logs | Cloud Logging | Log Analytics (KQL) |
| Static/media | GCS + CDN | Blob + Front Door/CDN |
| Domain + TLS | Cloud Run domain mapping / LB + managed cert | Container Apps custom domain + managed cert / Front Door |

## 4. Deployment verification checklist
1. `/healthz` returns 200 from the public URL.
2. Migrations ran; `showmigrations` clean.
3. Admin login works (CSRF origins set).
4. App uses attached identity, no keys in env.
5. Logs visible in the platform's log service.
6. A budget alert exists. Teardown script ready.
