# 08. DevOps, IaC, CI/CD, Observability

## Infrastructure as code
| | AWS | GCP | Azure |
|---|---|---|---|
| Native | CloudFormation, CDK | Infrastructure Manager (managed Terraform); Deployment Manager is deprecated | ARM templates and **Bicep** |
| Cross-cloud | Terraform / OpenTofu, Pulumi | same | same |

- Terraform is the practical common language across the three. Providers: `hashicorp/google`, `hashicorp/azurerm` (also `azapi` for new features).
- Azure Bicep compiles to ARM; clean syntax, no state file (Azure holds state). `az deployment group create -g RG -f main.bicep`.
- Terraform state: use remote backend (GCS bucket for GCP, Storage Account container for Azure) with locking.

Minimal Terraform shape:
```hcl
provider "google" { project = var.project  region = "asia-south1" }
resource "google_storage_bucket" "b" { name = "uniq-name" location = "ASIA-SOUTH1" }

provider "azurerm" { features {} }
resource "azurerm_resource_group" "rg" { name = "rg-demo" location = "centralindia" }
```

## CI/CD
| | AWS | GCP | Azure |
|---|---|---|---|
| Build | CodeBuild | Cloud Build | Azure Pipelines / GitHub Actions |
| Deploy orchestration | CodeDeploy / CodePipeline | Cloud Deploy | Azure Pipelines releases / Actions |
| Artifacts | ECR, CodeArtifact | Artifact Registry (docker, python, npm...) | ACR, Azure Artifacts |
| Source | CodeCommit (closed to new customers) | Source Repositories (deprecated direction) | Azure Repos |

GitHub Actions to cloud with **no stored keys** (OIDC):
- GCP: create a Workload Identity Pool + provider for GitHub, bind to a service account; use `google-github-actions/auth`.
- Azure: create an app registration (or user-assigned identity) with a federated credential for the repo/branch; use `azure/login` with `client-id`, `tenant-id`, `subscription-id`.

## Logging, metrics, tracing
| | AWS | GCP | Azure |
|---|---|---|---|
| Logs | CloudWatch Logs | Cloud Logging (Logs Explorer, log buckets, sinks) | Log Analytics workspace (query with **KQL**) |
| Metrics | CloudWatch Metrics | Cloud Monitoring (PromQL supported) | Azure Monitor Metrics |
| Alarms | CloudWatch Alarms | Alerting policies | Alert rules / action groups |
| Traces | X-Ray | Cloud Trace | Application Insights (OpenTelemetry-based) |
| APM | (X-Ray, third parties) | Cloud Profiler, Error Reporting | Application Insights |
| Audit | CloudTrail | Cloud Audit Logs | Activity Log |
| Dashboards | CloudWatch Dashboards | Monitoring dashboards | Azure dashboards / Workbooks / Grafana |

Notes:
- Cloud Run and Container Apps capture stdout/stderr automatically. Emit JSON lines; Cloud Logging parses `severity` and `message` keys.
- Azure Container Apps send logs to a Log Analytics workspace configured on the environment. Query example:
```kusto
ContainerAppConsoleLogs_CL
| where ContainerAppName_s == "web"
| where TimeGenerated > ago(1h)
| order by TimeGenerated desc
```
- For apps, use **OpenTelemetry** to stay portable; exporters exist for Cloud Trace and Azure Monitor.

## Cost management
- Set a budget and alert on day one in both clouds.
- GCP: Billing > Budgets & alerts; export billing to BigQuery for analysis. Use labels for cost attribution.
- Azure: Cost Management > Budgets; tags for attribution; Azure Advisor for savings suggestions.
- Delete stuff: `az group delete -n RG --yes --no-wait`; `gcloud projects delete PROJECT_ID` (30-day recovery window).

## CLI cheat sheet
| Task | gcloud | az |
|---|---|---|
| Login | `gcloud auth login` | `az login` |
| Current context | `gcloud config list` | `az account show` |
| Set project/subscription | `gcloud config set project ID` | `az account set -s ID` |
| List regions | `gcloud compute regions list` | `az account list-locations -o table` |
| Create group of resources | (project) `gcloud projects create ID` | `az group create -n RG -l LOC` |
| Enable service | `gcloud services enable X.googleapis.com` | `az provider register -n Microsoft.X` |
| List resources | `gcloud asset search-all-resources` / per-service list | `az resource list -g RG -o table` |
| Output formats | `--format=json|yaml|table(...)` | `-o json|table|tsv|yaml` and `--query` (JMESPath) |
| Get help | `gcloud help X` / `--help` | `az X --help`, `az find "text"` |
