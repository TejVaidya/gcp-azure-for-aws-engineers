# 05. Security: IAM, Identities, Secrets, Keys

## IAM translation table
| AWS idea | GCP | Azure |
|---|---|---|
| IAM user (long-lived creds) | User account / service account key (avoid keys) | Entra user / service principal secret (avoid secrets) |
| IAM role assumed by service | Service account attached to the resource | Managed identity |
| Policy JSON attached to identity | Role binding on a resource (policy attached to the resource) | Role assignment at a scope |
| Resource policy (bucket policy) | IAM policy on the resource, or ACL/IAM Conditions | RBAC on resource; some resources also have their own access policies/firewalls |
| Permission boundary / SCP | Organization Policy constraints; IAM deny policies | Azure Policy; deny assignments |
| Cross-account access | Grant principal from another project/org a role | Guest users, Lighthouse, or cross-tenant federation |
| OIDC federation (GitHub Actions to AWS) | Workload Identity Federation | Federated credential on an app registration / managed identity |

## GCP IAM essentials
- Policy = list of bindings `{role, members, condition?}` on a resource node. Inherited down the hierarchy.
- Role types: basic (owner/editor/viewer; too broad), predefined (e.g. `roles/storage.objectViewer`, `roles/run.invoker`, `roles/cloudsql.client`, `roles/secretmanager.secretAccessor`), custom.
- Service accounts are both identities and resources. To let CI deploy as a service account, grant `roles/iam.serviceAccountUser` on it.
- Impersonation: `gcloud ... --impersonate-service-account=SA_EMAIL`.
- Default compute service account often has Editor-level access; create dedicated per-service accounts instead.
- Audit: Cloud Audit Logs (Admin Activity always on; Data Access logs configurable).

Commands:
```
gcloud iam service-accounts create web-sa --display-name="web"
gcloud projects add-iam-policy-binding PROJECT_ID \
  --member="serviceAccount:web-sa@PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

## Azure RBAC essentials
- Assignment = (principal, role definition, scope). Scope can be management group, subscription, resource group, or a single resource. Inherited downward.
- Control plane vs data plane: `Contributor` can manage a storage account but cannot read blob data without a data-plane role.
- Managed identity: enable on a resource (system-assigned lives and dies with the resource; user-assigned is independent and reusable). The resource then gets tokens from the identity endpoint, with no secrets in config.
- Service principal: an app identity in Entra for CI/CD and automation. Prefer federated credentials (OIDC) over client secrets.
- Entra ID adds conditional access, MFA, groups, PIM (just-in-time elevation).

Commands:
```
az identity create -g RG -n web-id
az role assignment create --assignee <principalId> --role "Key Vault Secrets User" --scope <keyvault-resource-id>
```

## Secrets: Secrets Manager vs Secret Manager vs Key Vault
| | AWS Secrets Manager | GCP Secret Manager | Azure Key Vault |
|---|---|---|---|
| Stores | Secrets (JSON/strings) | Secrets (bytes), versioned | Secrets, Keys, Certificates |
| Versions | Staging labels (AWSCURRENT) | Numeric versions + `latest` alias | Version IDs + latest |
| Rotation | Built-in Lambda rotation | Rotation via Pub/Sub topic notifications + your function | Event Grid notifications; some auto-rotation for keys; secret rotation via your logic |
| Access | IAM policy | IAM role `secretAccessor` | RBAC role `Key Vault Secrets User` (preferred) or legacy access policies |
| Name scope | Region + account | Project (global resource with replication policy) | A named vault; secret name inside |
| Injection into runtime | ECS/Lambda env reference | Cloud Run env var or volume from secret | Container Apps secret reference to Key Vault; App Service Key Vault references |

Python examples:
```python
# GCP
from google.cloud import secretmanager
c = secretmanager.SecretManagerServiceClient()
v = c.access_secret_version(name="projects/PROJECT/secrets/DB_PASSWORD/versions/latest")
pw = v.payload.data.decode()

# Azure
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
pw = SecretClient("https://myvault.vault.azure.net", DefaultAzureCredential()).get_secret("DB-PASSWORD").value
```
Note: Key Vault secret names allow only letters, digits, and hyphens (no underscores).

Prefer platform injection (env/volume from the secret store at deploy time) over fetching from application code; fewer moving parts, easier local dev.

## KMS
- Cloud KMS: key rings > keys > versions. Customer-managed encryption keys (CMEK) supported on many services.
- Azure Key Vault Keys / Managed HSM; customer-managed keys on Storage, SQL, etc.
- Envelope encryption works as in AWS KMS.

## Network security
- Prefer private connectivity to databases and secrets. GCP: Private Service Connect / private IP. Azure: Private Endpoints + private DNS zones.
- Edge protection: Cloud Armor (GCP) and WAF policies on Front Door / App Gateway (Azure).
- Posture/threat tooling: Security Command Center (GCP), Defender for Cloud (Azure).

## Hardening checklist
1. No long-lived keys: use attached identities and OIDC federation for CI.
2. Least privilege with predefined/built-in roles.
3. Separate identities per workload.
4. Secrets in the secret store, never in images or git.
5. Budget alerts and audit logs on from day one.
