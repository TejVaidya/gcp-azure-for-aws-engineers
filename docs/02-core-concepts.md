# 02. Core Concepts: Where GCP and Azure Differ from AWS

## 1. Resource hierarchy
| | AWS | GCP | Azure |
|---|---|---|---|
| Top | Organization | Organization | Entra tenant (directory) |
| Grouping | OU | Folders | Management groups |
| Billing/isolation unit | Account | **Project** | **Subscription** |
| Logical grouping inside | (tags, stacks) | Labels | **Resource Group** (mandatory) |

- **GCP**: Organization > Folders > Projects > Resources. A Project holds resources, IAM policy, enabled APIs, and a linked billing account. IAM policies inherit downward. A project has a name, a globally unique **Project ID**, and a numeric **Project Number**.
- **Azure**: Tenant > Management Groups > Subscriptions > Resource Groups > Resources. Every resource must live in exactly one resource group. Deleting a resource group deletes everything in it, which is a handy lab cleanup trick.
- Mental model: GCP Project is roughly an AWS account (without the heavy account setup). Azure Subscription is the billing/quota boundary, and Resource Group is a lifecycle bucket (like one CloudFormation stack).

## 2. Identity and access
- **AWS**: users, groups, roles, JSON policies. Cross-account via AssumeRole.
- **GCP**: IAM binds a **principal** (user, group, service account) to a **role** (a set of permissions) on a **resource** (org/folder/project/resource). No separate policy documents per user. Roles can be basic (Owner/Editor/Viewer; avoid), predefined (preferred), or custom. Workloads authenticate as **service accounts**; use attached service accounts or Workload Identity Federation instead of downloaded JSON keys.
- **Azure**: people and apps live in **Microsoft Entra ID** (formerly Azure AD). Permissions come from **Azure RBAC** role assignments (principal + role + scope). Built-in roles include Owner, Contributor, Reader, and many service-specific ones. Workloads use **managed identities** (system-assigned or user-assigned), the equivalent of instance/task roles. Data-plane access (e.g. blob read) often needs a separate data role such as Storage Blob Data Reader, even if you are Owner.

## 3. Regions and zones
- All three have regions with multiple zones. India examples: GCP `asia-south1` (Mumbai), `asia-south2` (Delhi); Azure `centralindia` (Pune), `southindia` (Chennai), `westindia` (Mumbai). Confirm availability per service.
- Not every service exists in every region, and availability zones may vary. Check before picking a region.

## 4. Networking model
- **AWS VPC** is regional with subnets per AZ.
- **GCP VPC** is **global**; subnets are regional. Instances in different regions in one VPC can reach each other privately without peering. Firewall rules are defined at the VPC and target by network tags or service accounts. The default network exists in new projects (often better to create a custom one).
- **Azure VNet** is regional; subnets span the region's zones. Traffic rules use **NSGs** attached to subnets or NICs. Cross-VNet needs peering. Many PaaS services use **Private Endpoints** or service endpoints.
- Serverless needs special wiring for private DB access: GCP Cloud Run uses **Direct VPC egress** or Serverless VPC Access connector; Azure Container Apps environments can be placed in a VNet.

## 5. Enabling services
- GCP: APIs are off by default per project. First step is `gcloud services enable <api>`. A missing API is a common "permission denied" cause.
- Azure: some services need **resource provider registration** per subscription (`az provider register --namespace Microsoft.App`). Portals often do it for you; CLI may not.

## 6. Billing
- GCP: Billing Account linked to projects. Budgets send alerts but do not auto-stop spending unless you wire up automation.
- Azure: Subscription belongs to a billing scope; Cost Management has budgets and alerts. Same caveat, alerts do not stop spending by themselves.
- Always set a budget alert first. Delete lab resources with `az group delete` or `gcloud projects delete`.

## 7. CLIs and tools
| Task | AWS | GCP | Azure |
|---|---|---|---|
| CLI | `aws` | `gcloud` (plus `bq`; `gsutil` is legacy, prefer `gcloud storage`) | `az` (plus `azcopy`) |
| Login | `aws configure sso` | `gcloud auth login`, `gcloud auth application-default login` | `az login` |
| Set context | profile / `AWS_REGION` | `gcloud config set project ID` | `az account set --subscription ID` |
| Browser shell | CloudShell | Cloud Shell | Cloud Shell |
| Python SDKs | boto3 | `google-cloud-*` libraries | `azure-*` libraries (`azure-identity`, `azure-storage-blob`) |

Auth in code: both SDKs use a credential chain. GCP: Application Default Credentials (ADC). Azure: `DefaultAzureCredential`. Same idea as boto3's default chain; they pick up env vars, CLI login, or the attached identity.

## 8. Naming rules (frequent errors)
- GCP bucket names and project IDs are globally unique.
- Azure Storage Account names: 3 to 24 chars, lowercase letters and digits only, globally unique. Key Vault, ACR, and App Service names are also globally unique (DNS-based).
- Azure resource names often become DNS names, so avoid underscores and capitals.
