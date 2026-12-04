# 03. Storage and Databases

## Object storage: S3 vs GCS vs Blob

| Concept | S3 | GCS | Azure Blob |
|---|---|---|---|
| Container | Bucket | Bucket | Storage Account > Container |
| Object type | Object | Object | Block / Append / Page blob |
| Classes/tiers | Standard, IA, Glacier... | Standard, Nearline, Coldline, Archive | Hot, Cool, Cold, Archive |
| Access control | IAM + bucket policy + ACL | IAM (use **uniform bucket-level access**) | RBAC, SAS tokens, access keys |
| Temp URLs | Presigned URL | **Signed URL** | **SAS token** (shared access signature) |
| Lifecycle | Lifecycle rules | Lifecycle rules (SetStorageClass/Delete) | Lifecycle management policy |
| Versioning | Yes | Object versioning | Blob versioning + soft delete |
| Events | S3 events to SNS/SQS/Lambda | Pub/Sub notifications / Eventarc | Event Grid blob events |
| Static site | S3 website | GCS bucket as site behind LB | Static website on Storage Account / Static Web Apps |
| Redundancy | Region + replication | Regional / dual-region / multi-region location types | LRS, ZRS, GRS, GZRS, RA-GRS |
| Big-data FS | S3 (Hive layout) | GCS | **ADLS Gen2** (hierarchical namespace on the account) |

Key differences:
- **Azure Storage Account** is a parent resource that also hosts Files, Queues, and Tables. Pick redundancy and performance at the account level.
- Azure has **access keys** on the account (like a root password for storage). Prefer Entra ID auth with RBAC data roles (`Storage Blob Data Contributor`) or SAS with short expiry. Consider disabling shared key access.
- GCS location types (region / dual-region / multi-region) are chosen at bucket creation and cannot be changed.
- Azure and GCS are strongly consistent for object operations, like S3 today.

Django storage backends: `django-storages` supports `S3Boto3Storage`, `GoogleCloudStorage`, and `AzureStorage`. Swap the backend and settings; the code using `default_storage` stays the same.

Python snippets (illustrative):
```python
# GCS
from google.cloud import storage
client = storage.Client()
blob = client.bucket("my-bucket").blob("a/b.txt")
blob.upload_from_string("hi")
url = blob.generate_signed_url(version="v4", expiration=3600)  # needs signing-capable creds

# Azure Blob
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient
svc = BlobServiceClient("https://<account>.blob.core.windows.net", credential=DefaultAzureCredential())
svc.get_container_client("c").upload_blob("a/b.txt", b"hi")
```

CLI:
```
gcloud storage buckets create gs://NAME --location=asia-south1
gcloud storage cp file.txt gs://NAME/
az storage account create -n NAME -g RG -l centralindia --sku Standard_LRS
az storage container create --account-name NAME -n c --auth-mode login
az storage blob upload --account-name NAME -c c -f file.txt -n file.txt --auth-mode login
```

## Relational: RDS vs Cloud SQL vs Azure Database

| | RDS Postgres | Cloud SQL for PostgreSQL | Azure Database for PostgreSQL (Flexible Server) |
|---|---|---|---|
| HA | Multi-AZ | Regional HA (standby in another zone) | Zone-redundant or same-zone HA |
| Read scaling | Read replicas | Read replicas | Read replicas |
| Backups | Automated + PITR | Automated + PITR | Automated + PITR |
| Private access | VPC subnet group | Private IP (private services access) or Cloud SQL Auth Proxy / connectors | VNet integration (private access) or Private Endpoint |
| Connection pooling | RDS Proxy | Managed connection pooling option / PgBouncer | Built-in PgBouncer option |
| Extensions | Allow-list | Allow-list of supported extensions | Allow-list (enable via server parameter `azure.extensions`) |
| Upgraded variant | Aurora | AlloyDB | (none direct) |

Notes:
- **Cloud SQL Auth Proxy** (or language connectors) gives IAM-based, TLS-secured connections without allowlisting IPs. Cloud Run has a built-in Cloud SQL connection via the `--add-cloudsql-instances` flag, which mounts a Unix socket.
- Azure Flexible Server networking is chosen at creation: public access with firewall rules, or private access in a delegated subnet. Changing between them later is limited, so decide early.
- Both support Entra / IAM database authentication in addition to passwords.
- Terminology: Azure also has **Azure SQL Database** (SQL Server engine) and older "Single Server" Postgres (retired). Be sure you pick Flexible Server.

## NoSQL
| | DynamoDB | GCP | Azure |
|---|---|---|---|
| Key-value / doc | DynamoDB | Firestore (docs), Bigtable (huge wide-column) | Cosmos DB |
| Capacity | RCU/WCU or on-demand | Firestore ops-based; Bigtable nodes | Request Units (RU/s), autoscale or serverless |
| Global | Global tables | Multi-region Firestore / Spanner | Multi-region writes in Cosmos DB |

Cosmos DB specifics: pick the API at account creation (NoSQL, MongoDB, Cassandra, Gremlin, Table, PostgreSQL). Partition key choice matters like DynamoDB's partition key.

## Cache
| | ElastiCache Redis | Memorystore | Azure |
|---|---|---|---|
| Service | ElastiCache | Memorystore for Redis / Valkey / Redis Cluster | Azure Cache for Redis / Azure Managed Redis |
| Access | In VPC | Private IP in VPC, needs VPC connectivity from serverless | Public endpoint with TLS+key, or Private Endpoint |

Celery with Redis broker works the same everywhere, just point `CELERY_BROKER_URL` to the managed Redis (use `rediss://` for TLS).

## Quick migration cheat sheet (RDS to Cloud SQL / Azure PG)
1. Use native tools (`pg_dump`/`pg_restore`) for small DBs.
2. Use Database Migration Service (GCP DMS) or Azure Database Migration Service for online migration.
3. Match extension list and major version first.
