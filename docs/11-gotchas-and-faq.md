# 11. Gotchas and FAQ

## Top gotchas for AWS engineers

### GCP
1. **API not enabled**: errors like "API has not been used in project" mean run `gcloud services enable`.
2. **Default service account is over-privileged**. Create per-service accounts.
3. **Service account keys**: avoid; use attached identity, impersonation, or Workload Identity Federation.
4. **Global VPC surprise**: one VPC spans regions; firewall rules apply VPC-wide unless targeted by tag or service account.
5. **Cloud Run is request-driven**: CPU may be throttled outside requests (depending on settings), so background threads and Celery workers can stall.
6. **BigQuery dataset location** is fixed; cross-location joins fail.
7. **Budget alerts do not cap spend**.
8. **Project deletion** has a recovery window, but resources stop immediately.
9. Cloud SQL private IP needs private services access configured on the VPC.
10. Cloud Storage signed URLs need credentials capable of signing (on Cloud Run, use IAM `signBlob` permission via the service account).

### Azure
1. **Resource providers must be registered** in the subscription before some services work.
2. **Control-plane vs data-plane RBAC**: Owner on a storage account does not grant blob data access.
3. **Globally unique names** (storage, ACR, Key Vault, web apps) and character limits.
4. **Key Vault secret names**: no underscores. Also soft-delete and purge protection mean deleted vault names stay reserved until purged.
5. **Role assignment propagation delay**: a few minutes; "forbidden" right after granting is normal.
6. **Postgres Flexible Server networking** is fixed at creation (public vs private).
7. **Quota limits per region per subscription** (vCPU quotas); new subscriptions may need quota increases or another region.
8. **APIM provisioning is slow** on classic tiers; and some tiers are costly to leave running.
9. **Region/SKU availability** varies; `az vm list-skus` helps.
10. **Container Apps**: min replicas 0 means cold starts; set min 1 for always-on web or workers if needed.

## Vocabulary crosswalk
| Say this on AWS | Say this on GCP | Say this on Azure |
|---|---|---|
| Account | Project | Subscription |
| Region/AZ | Region/Zone | Region/Availability Zone |
| Tag | Label (resource) / Network tag (firewall) | Tag |
| IAM role | Service account (workload) / Role (permission set) | Managed identity / Role (RBAC) |
| ARN | Full resource name `projects/p/...` | Resource ID `/subscriptions/.../resourceGroups/...` |
| Parameter Store | Secret Manager | App Configuration |
| Presigned URL | Signed URL | SAS URL |
| Stack | Deployment (IM) | Resource group + deployment |
| Console | Cloud Console | Azure Portal |

## FAQ

**Q: What replaces S3 + Athena for a data lake?**
GCS + BigQuery (external/BigLake tables or loaded native tables) on GCP; ADLS Gen2 + Synapse serverless or Fabric Lakehouse on Azure.

**Q: What replaces Firehose?**
GCP: Pub/Sub subscription types (BigQuery, Cloud Storage) or Dataflow templates. Azure: Event Hubs Capture, Stream Analytics, or Fabric Eventstream.

**Q: Is there an RDS Proxy equivalent?**
Cloud SQL has managed connection pooling and the Auth Proxy; Azure Flexible Server offers built-in PgBouncer. For Django on serverless, also consider `CONN_MAX_AGE` and PgBouncer.

**Q: Should I use Terraform or native IaC?**
Terraform if you want one language across clouds. Bicep is excellent if you are Azure-only; Infrastructure Manager runs Terraform on GCP.

**Q: Cloud Run vs Container Apps?**
Very similar. Container Apps has richer scaling (KEDA) and Dapr, jobs, and multi-container apps in an environment; Cloud Run has simpler UX, fast deploys, and strong integration with Google networking and IAM invoker auth.

**Q: How do I do cross-cloud?**
Use portable pieces: containers, Postgres, Redis, Terraform, OpenTelemetry, OIDC federation. Keep cloud-specific code to thin adapters (storage backend, secrets loader).

## Interview-style questions (practice answering aloud)
1. Explain how a request reaches a Django app on Cloud Run vs Container Apps.
2. How do you give a service access to a secret without storing credentials?
3. Compare Pub/Sub and Event Hubs.
4. Design a log-ingest pipeline that lands Parquet in object storage and is queryable by SQL on each cloud.
5. How does GCP IAM inheritance differ from Azure RBAC scope inheritance?
6. Why can an Azure Owner fail to read a blob?
7. How would you migrate an RDS Postgres database to Cloud SQL with minimal downtime?
8. Compare API Gateway (AWS), API Gateway (GCP), and APIM.
9. What are the networking options for Cloud Run to reach a private database?
10. How do you structure CI/CD with no long-lived cloud credentials?

## Useful official starting points
- Google Cloud: "Google Cloud for AWS professionals" comparison guide in the docs; Cloud Skills Boost labs.
- Microsoft: "Azure for AWS professionals" on Microsoft Learn; Microsoft Learn learning paths.
- Always confirm current names/limits in the docs.
