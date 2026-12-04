# 10. Study Plan and Labs

Assumes about 6 to 8 focused hours per week; stretch or compress as needed. Each lab ends with teardown. Always create a budget alert first.

## Week 1: Foundations
- Create accounts (check current free tier/credit offers on each pricing page), set budgets and alerts.
- Install `gcloud` and `az`; log in; set default project / subscription.
- Read docs 01 and 02.
- Lab 1A (GCP): create a project, enable APIs, create a bucket, upload a file, generate a signed URL.
- Lab 1B (Azure): create a resource group, Storage Account, container, upload a blob, generate a SAS token; then delete the resource group.
- Checkpoint: explain Project vs Subscription vs Resource Group, and service account vs managed identity.

## Week 2: Compute and containers
- Read doc 04.
- Lab 2A: containerize a hello-world Django app. Deploy to **Cloud Run**; inspect revisions, logs, env vars.
- Lab 2B: same image to **Azure Container Apps** via ACR.
- Lab 2C (optional): a VM on each (Compute Engine, Azure VM), SSH via IAP / Bastion or serial console; startup script installs nginx.
- Checkpoint: compare cold start, scaling config, deploy UX.

## Week 3: Databases and secrets
- Read docs 03 and 05.
- Lab 3A: Cloud SQL Postgres + Secret Manager + Cloud Run connection via socket.
- Lab 3B: Azure Postgres Flexible Server + Key Vault + managed identity from Container Apps.
- Lab 3C: add Redis on each, point Celery at it.
- Checkpoint: no passwords in code or image; identities have least privilege.

## Week 4: API and networking
- Read doc 06.
- Lab 4A: put **API Gateway** (OpenAPI spec) in front of Cloud Run; add API key requirement.
- Lab 4B: create **APIM** (pick a quick tier such as Consumption or a v2 tier) in front of Container Apps; add rate-limit and JWT policies.
- Lab 4C: custom VPC/VNet, private connectivity to DB, NAT for egress.
- Checkpoint: draw both architectures and label every network hop.

## Week 5: Data and streaming (Athena and Firehose)
- Read doc 07.
- Lab 5A: load Parquet/CSV into GCS, query with **BigQuery external table**, then load into a native partitioned table; compare bytes scanned (`--dry_run`).
- Lab 5B: upload to ADLS/Blob, query with **Synapse serverless** or Fabric Lakehouse SQL endpoint.
- Lab 5C: Firehose-like pipeline. GCP: Pub/Sub topic with BigQuery subscription. Azure: Event Hubs with Capture to Blob; query captured Avro.
- Checkpoint: write the Firehose-to-Athena architecture on both clouds from memory.

## Week 6: DevOps and observability
- Read doc 08.
- Lab 6A: GitHub Actions deploying to Cloud Run using Workload Identity Federation (no JSON key).
- Lab 6B: GitHub Actions deploying to Container Apps using OIDC federated credential.
- Lab 6C: Terraform (or Bicep for Azure) for the whole Week 3 stack.
- Lab 6D: write a log query and an alert on each platform (Logs Explorer; KQL).

## Week 7 and onward: Real project
- Use doc 09 as the blueprint; deploy the real project to both clouds; document differences.

## Optional certification path (if useful for your resume)
- Azure: AZ-900 (fundamentals), then AZ-204 (developer) or AZ-305/AZ-104 as needed.
- GCP: Cloud Digital Leader, then Associate Cloud Engineer or Professional Cloud Developer.
- Check current exam codes and objectives on the vendors' sites.

## Cost hygiene rules
1. Budget alerts before anything else.
2. One project / one resource group per lab; delete when done.
3. Watch for always-on items: APIM (some tiers), App Gateway, Load balancers, NAT gateways, Cloud SQL / Postgres servers, Memorystore, Azure Cache, public IPs.
4. Stop or delete VMs; remember disks and IPs persist.
5. Check the billing page the next day.

## Teardown
```
az group delete -n RG --yes --no-wait
gcloud projects delete PROJECT_ID
```
