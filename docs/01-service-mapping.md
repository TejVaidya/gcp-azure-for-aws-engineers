# 01. Service Mapping: AWS to GCP to Azure

"Closest equivalent" does not mean identical. Notes call out the biggest differences.

## Storage
| AWS | GCP | Azure | Notes |
|---|---|---|---|
| S3 | Cloud Storage (GCS) | Blob Storage (in a Storage Account) | GCS bucket names are global. Azure blob containers live inside a Storage Account, whose name is globally unique. |
| S3 Glacier | GCS Nearline/Coldline/Archive classes | Blob Cool/Cold/Archive tiers | GCP uses storage classes on the same bucket; Azure uses access tiers. |
| EBS | Persistent Disk / Hyperdisk | Managed Disks | |
| EFS | Filestore | Azure Files (NFS/SMB) | |
| Storage Gateway / DataSync | Storage Transfer Service | AzCopy / Data Box / Storage Mover | |

## Compute
| AWS | GCP | Azure | Notes |
|---|---|---|---|
| EC2 | Compute Engine | Virtual Machines | |
| Auto Scaling Group | Managed Instance Group (MIG) | VM Scale Sets (VMSS) | |
| Spot Instances | Spot VMs | Spot VMs | |
| Lambda | Cloud Run functions (formerly Cloud Functions) | Azure Functions | |
| ECS + Fargate | Cloud Run | Azure Container Apps | Cloud Run and Container Apps are the "serverless containers" sweet spot. |
| EKS | GKE | AKS | |
| ECR | Artifact Registry | Azure Container Registry (ACR) | |
| Elastic Beanstalk | App Engine | App Service | |
| Batch | Batch (GCP) / Cloud Run jobs | Azure Batch / Container Apps jobs | |
| Lightsail | (none direct) | (none direct) | Use small VMs or Cloud Run / App Service. |

## Databases
| AWS | GCP | Azure | Notes |
|---|---|---|---|
| RDS (Postgres/MySQL/SQL Server) | Cloud SQL | Azure Database for PostgreSQL/MySQL (Flexible Server), Azure SQL Database | |
| Aurora | AlloyDB (Postgres-compatible) | Flexible Server (no direct Aurora clone); Azure SQL Hyperscale for SQL Server | |
| DynamoDB | Firestore (documents), Bigtable (wide-column) | Cosmos DB | Cosmos DB is multi-model with several APIs. |
| ElastiCache (Redis) | Memorystore | Azure Cache for Redis / Azure Managed Redis | Azure's Redis offerings are changing; confirm which is current. |
| Redshift | BigQuery | Synapse dedicated pool / Microsoft Fabric warehouse | BigQuery is serverless, with storage and compute separated. |
| DocumentDB | Firestore | Cosmos DB (MongoDB API) | |
| Neptune | (none managed graph; use Spanner Graph or partner) | Cosmos DB (Gremlin API) | |
| Spanner (n/a in AWS) | Spanner | Cosmos DB / Azure SQL Hyperscale | Spanner is globally consistent relational. |

## Security and identity
| AWS | GCP | Azure | Notes |
|---|---|---|---|
| IAM (users, roles, policies) | Cloud IAM (principals + roles on resources) | Entra ID (identity) + Azure RBAC (permissions) | |
| IAM Role for EC2/Lambda | Service Account attached to resource | Managed Identity | Prefer attached identities over keys everywhere. |
| STS AssumeRole | Service account impersonation / Workload Identity Federation | Managed identity / federated credentials | |
| Secrets Manager | Secret Manager | Key Vault (secrets) | |
| SSM Parameter Store | Secret Manager / Runtime Config | App Configuration / Key Vault | |
| KMS | Cloud KMS | Key Vault keys / Managed HSM | |
| ACM | Certificate Manager | Key Vault certificates / App Service managed certs | |
| Cognito | Identity Platform / Firebase Auth | Entra External ID (formerly Azure AD B2C) | |
| WAF / Shield | Cloud Armor | Azure WAF (on Front Door / App Gateway), DDoS Protection | |
| Organizations / SCP | Resource Manager org policies | Management groups + Azure Policy | |
| GuardDuty / Security Hub | Security Command Center | Defender for Cloud | |

## Networking and delivery
| AWS | GCP | Azure | Notes |
|---|---|---|---|
| VPC | VPC (global) | Virtual Network (VNet, regional) | |
| Security Groups / NACLs | VPC firewall rules / firewall policies | Network Security Groups (NSG) | |
| ALB / NLB | Cloud Load Balancing | Application Gateway / Azure Load Balancer / Front Door | |
| CloudFront | Cloud CDN | Front Door / Azure CDN | |
| Route 53 | Cloud DNS | Azure DNS | |
| API Gateway | API Gateway; Apigee for full API management | API Management (APIM) | |
| PrivateLink | Private Service Connect | Private Link / Private Endpoint | |
| NAT Gateway | Cloud NAT | NAT Gateway | |
| Direct Connect | Cloud Interconnect | ExpressRoute | |
| Transit Gateway | Network Connectivity Center | Virtual WAN / VNet peering hubs | |

## Data, analytics, streaming, messaging
| AWS | GCP | Azure | Notes |
|---|---|---|---|
| Athena | BigQuery (external tables / BigLake over GCS) | Synapse serverless SQL / Fabric SQL endpoint | |
| Glue (ETL, catalog) | Dataflow, Dataproc, Data Fusion, Dataplex | Data Factory, Synapse pipelines, Purview (catalog) | |
| Kinesis Data Streams | Pub/Sub | Event Hubs | |
| Data Firehose | Pub/Sub subscriptions to BigQuery/GCS, Dataflow templates | Event Hubs Capture, Stream Analytics, Data Factory | No single product is a 1:1 clone. |
| SQS | Pub/Sub (pull) / Cloud Tasks | Service Bus queues / Storage Queues | |
| SNS | Pub/Sub | Event Grid / Service Bus topics | |
| EventBridge | Eventarc | Event Grid | |
| Step Functions | Workflows | Logic Apps / Durable Functions | |
| EMR | Dataproc | HDInsight / Synapse Spark / Databricks | |
| QuickSight | Looker / Looker Studio | Power BI | |
| Lake Formation | Dataplex | Purview + Fabric | |
| OpenSearch | (Elastic on GCP, Vertex search) | Azure AI Search / Elastic | |

## DevOps, management, observability
| AWS | GCP | Azure | Notes |
|---|---|---|---|
| CloudWatch Logs/Metrics | Cloud Logging / Cloud Monitoring | Azure Monitor / Log Analytics | |
| CloudTrail | Cloud Audit Logs | Activity Log (+ diagnostic settings) | |
| X-Ray | Cloud Trace | Application Insights | |
| CloudFormation | Infrastructure Manager (Terraform-based) | ARM templates / Bicep | Terraform works on all three. |
| CodeBuild / CodePipeline | Cloud Build / Cloud Deploy | Azure Pipelines (Azure DevOps) / GitHub Actions | |
| Systems Manager | OS Config / Compute tooling | Azure Automation / Update Manager | |
| Cost Explorer / Budgets | Billing reports / Budgets & alerts | Cost Management + Billing | |
| Trusted Advisor | Recommender | Azure Advisor | |

## AI/ML (for later)
| AWS | GCP | Azure |
|---|---|---|
| SageMaker | Vertex AI | Azure Machine Learning / Azure AI Foundry |
| Bedrock | Vertex AI (Model Garden) | Azure OpenAI / AI Foundry |
