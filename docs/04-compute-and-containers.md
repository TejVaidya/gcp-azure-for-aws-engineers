# 04. Compute and Containers

## Decision guide for a Dockerized Django app
| Need | AWS | GCP | Azure |
|---|---|---|---|
| Full control VM | EC2 | Compute Engine | Virtual Machines |
| Serverless containers (HTTP) | App Runner / ECS Fargate | **Cloud Run** | **Container Apps** |
| PaaS (code or container) | Elastic Beanstalk | App Engine | **App Service** |
| Kubernetes | EKS | GKE (Autopilot or Standard) | AKS |
| Functions | Lambda | Cloud Run functions | Azure Functions |
| Batch / run-to-completion | AWS Batch, ECS task | Cloud Run jobs | Container Apps jobs |

Default recommendation for a Python backend: Cloud Run on GCP, Container Apps on Azure (or App Service if you want a more traditional PaaS).

## VMs
- EC2 instance types map to GCP machine families (E2/N2/C3...) and Azure VM series (B, D, E, F...). Burstable: AWS T-series, GCP E2 shared-core, Azure B-series.
- Instance profile (AWS) becomes service account attached to VM (GCP) or managed identity on VM (Azure).
- Startup scripts: user-data becomes `--metadata startup-script=...` (GCP) or custom data / cloud-init (Azure).
- Autoscaling: ASG becomes MIG with instance template (GCP) or VMSS (Azure).
- SSH: GCP offers OS Login (IAM-based) and IAP TCP tunneling; Azure offers Bastion or JIT access. No need for open port 22 on the internet.

## Cloud Run (GCP)
- Deploy any container that listens on `$PORT` (default 8080). Scale to zero, scale up on concurrent requests. A single instance can handle many concurrent requests (default concurrency is high; tune per app).
- Billing is per request/CPU time (request-based) or always-allocated CPU option; check current pricing docs.
- Services (HTTP) and Jobs (batch). Revisions are immutable; traffic splitting between revisions.
- Config: env vars, secrets from Secret Manager (as env or mounted file), service account for identity, VPC connectivity for private resources, Cloud SQL connection.
- Ingress and auth: public or require IAM auth (`roles/run.invoker`); can sit behind a global external load balancer.
- Deploy: `gcloud run deploy web --image IMAGE --region asia-south1 --allow-unauthenticated`
- From source (builds with buildpacks): `gcloud run deploy web --source .`
- Background workers (Celery) don't fit request-driven scaling well. Options: Cloud Run with CPU always allocated and min instances (it needs to serve HTTP health), Cloud Run worker pools (newer feature, check availability), a small GCE VM, or GKE. Alternatively re-architect to Pub/Sub push or Cloud Tasks to HTTP endpoints.

## Azure Container Apps
- Built on Kubernetes + KEDA + Dapr, but you do not manage clusters. Environment (shared network/log boundary) holds multiple container apps.
- Scales to zero; scale rules include HTTP concurrency, queue length (Service Bus, Storage Queue), CPU/memory, and custom KEDA scalers (e.g. Redis list length). This makes **Celery workers** easy to fit via KEDA.
- Revisions with traffic splitting, secrets (can reference Key Vault), managed identity, ingress (external/internal), jobs for scheduled/one-off work.
- Plans: Consumption (pay-per-use) and Dedicated workload profiles.
- Deploy: `az containerapp create ... --image ... --target-port 8000 --ingress external`

## Azure App Service
- PaaS with built-in deployment slots, custom domains, managed certs, autoscale. Runs code (Python runtime with gunicorn) or containers.
- Plans (App Service Plan) define the VM size and are shared by multiple apps. Cost is by plan, not per request.
- Good fit when you want simple, always-on hosting; WebJobs or separate worker app for Celery.

## GCP App Engine
- Standard (sandboxed runtimes, scales to zero) or Flexible (containers on VMs). Largely superseded by Cloud Run for new projects.

## Serverless functions
| | Lambda | Cloud Run functions | Azure Functions |
|---|---|---|---|
| Triggers | API GW, S3, SQS, EventBridge... | HTTP, Pub/Sub, GCS, Eventarc | HTTP, Blob, Queue, Service Bus, Timer, Event Hub... (declarative bindings) |
| Python model | handler(event, context) | `functions-framework`, request handlers | Decorators in v2 programming model, input/output bindings |
| Long-running | Step Functions | Workflows | Durable Functions |

Azure Functions plans: Consumption, Flex Consumption, Premium, Dedicated. Check which are current when you choose.

## Kubernetes
- GKE Autopilot: Google manages nodes, you pay per pod resources. GKE Standard: manage node pools.
- AKS: managed control plane, you manage node pools (or use AKS Automatic).
- Both integrate with their registry, identity (Workload Identity on GKE; Workload Identity / managed identity on AKS), and load balancers.

## Container registries
- Artifact Registry: `REGION-docker.pkg.dev/PROJECT/REPO/IMAGE:TAG`. Configure Docker auth with `gcloud auth configure-docker REGION-docker.pkg.dev`.
- ACR: `NAME.azurecr.io/IMAGE:TAG`. `az acr login -n NAME`. `az acr build` builds in the cloud without local Docker.
