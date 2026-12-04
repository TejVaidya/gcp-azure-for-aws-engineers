# 07. Data, Analytics, Streaming, Messaging

## Athena equivalents

### BigQuery (GCP)
- Serverless data warehouse. Storage and compute are separated; you query with standard SQL (GoogleSQL).
- Native tables stored in BigQuery's columnar storage (not S3-like files you manage). Also supports **external tables** and **BigLake tables** over files in GCS (Parquet/ORC/Avro/CSV/JSON).
- Pricing models: on-demand (bytes processed) or capacity/slots editions. Confirm current pricing in docs.
- Cost controls: partition by date, cluster by columns, `SELECT` only needed columns (columnar), use `--dry_run` (`bq query --dry_run`) to estimate bytes scanned, set maximum bytes billed.
- Concepts: project > dataset > table. Datasets have a location (e.g. `asia-south1` or `US`), and queries cannot join across locations.
- Great extras: streaming inserts, scheduled queries, BigQuery ML, views and materialized views.

```
bq mk --dataset --location=asia-south1 mydataset
bq query --use_legacy_sql=false 'SELECT COUNT(*) FROM `proj.mydataset.events`'
bq load --source_format=PARQUET mydataset.events gs://bucket/events/*.parquet
```

### Synapse serverless SQL pool / Fabric (Azure)
- Query files in ADLS/Blob with T-SQL (`OPENROWSET`) or define external tables. Pay by data processed (serverless pool). Closest to Athena in feel.
- **Microsoft Fabric** is the newer unified analytics platform (OneLake, Lakehouse, Warehouse, Power BI). Azure's strategy leans toward Fabric; for a quick Athena-like lab either Synapse serverless or a Fabric Lakehouse SQL endpoint works.
- For Postgres/analytics style: Azure Data Explorer (Kusto, KQL) is excellent for logs/time series.

Athena concept mapping:
| Athena | BigQuery | Synapse serverless |
|---|---|---|
| Glue Data Catalog database/table | Dataset/table (external or native) | External data source + external table / views |
| Partition projection / Hive partitions | Hive partitioning options on external tables; or native partitioned tables | Wildcards + `filepath()` function |
| CTAS | `CREATE TABLE AS SELECT` | CETAS (`CREATE EXTERNAL TABLE AS SELECT`) |
| Workgroups with limits | Reservations / quotas / max bytes billed | Cost control settings per pool |

## ETL / Glue equivalents
| Glue feature | GCP | Azure |
|---|---|---|
| Spark ETL jobs | Dataproc Serverless / Dataflow (Beam) | Synapse Spark / Databricks / Fabric notebooks |
| Visual ETL | Data Fusion | Data Factory mapping data flows |
| Crawlers + catalog | Dataplex / BigQuery metadata | Microsoft Purview / Fabric |
| Orchestration | Cloud Composer (managed Airflow), Workflows | Data Factory pipelines, Logic Apps |

## Streaming ingestion: Kinesis and Data Firehose

### Kinesis Data Streams equivalents
- GCP **Pub/Sub**: global, fully managed messaging; topics and subscriptions (pull, push, BigQuery, Cloud Storage). No shard management. Message retention configurable. Ordering keys optional.
- Azure **Event Hubs**: partitioned log (Kafka-like). Throughput units / processing units; **Kafka-compatible endpoint**. Consumer groups. Retention configurable.

### Data Firehose equivalents (deliver streams to S3/Redshift/OpenSearch/HTTP with buffering and transforms)
No exact single service. Typical replacements:

| Firehose pattern | GCP | Azure |
|---|---|---|
| Stream to object storage with batching | Pub/Sub **Cloud Storage subscription** (writes files with batch size/time settings) | Event Hubs **Capture** (Avro to Blob/ADLS) |
| Stream into warehouse | Pub/Sub **BigQuery subscription**, or BigQuery Storage Write API | Stream Analytics to Synapse/SQL; Fabric Eventstream to Lakehouse/Eventhouse |
| Transform in flight | **Dataflow** templates (Pub/Sub to BigQuery/GCS) with UDFs | **Stream Analytics** (SQL-like) / Functions / Fabric Eventstream |
| HTTP endpoint destination | Pub/Sub push subscription | Event Grid / Functions |
| Buffering by size/interval | subscription settings (GCS: max duration / bytes) | Capture time/size windows |
| Format conversion to Parquet | Dataflow templates | Stream Analytics output formats / Fabric |

Typical architecture sketches:
- GCP: `Producer -> Pub/Sub topic -> (BigQuery subscription) -> BigQuery`, or `-> Dataflow -> GCS/BigQuery`.
- Azure: `Producer -> Event Hubs -> Capture -> ADLS (Parquet/Avro) -> Synapse serverless/Fabric query`, or `-> Stream Analytics -> SQL/Power BI`.

## Queues, topics, events
| Pattern | AWS | GCP | Azure |
|---|---|---|---|
| Work queue (at-least-once, visibility timeout) | SQS | Pub/Sub pull subscription (ack deadline), Cloud Tasks (HTTP target queue with rate control) | Service Bus queue (peek-lock), Storage Queue (simple) |
| Fan-out pub/sub | SNS (+SQS) | Pub/Sub topic with many subscriptions | Service Bus topic/subscriptions, Event Grid |
| Event routing | EventBridge | Eventarc | Event Grid |
| FIFO / ordering | SQS FIFO | Ordering keys | Service Bus sessions |
| DLQ | Redrive policy | Dead-letter topic on subscription | Built-in dead-letter sub-queue |
| Delay / scheduling | DelaySeconds, EventBridge Scheduler | Cloud Tasks schedule, Cloud Scheduler | Scheduled messages, Logic Apps/Functions timers |

Celery brokers: Redis or RabbitMQ work anywhere. SQS transport has no direct GCP equivalent in Celery. Azure Service Bus and Storage Queues have kombu transports (check maturity); simplest is Redis on both clouds.

## Orchestration
- Step Functions to **Workflows** (GCP, YAML/JSON steps, HTTP calls) and **Logic Apps** (Azure low-code) / **Durable Functions** (code-based).
- Scheduled jobs: EventBridge Scheduler to **Cloud Scheduler** (GCP), Azure Functions timer trigger / Logic Apps recurrence / Container Apps jobs with cron.

## BI
- QuickSight to Looker Studio (free, simple) or Looker (enterprise); Power BI on Azure.
