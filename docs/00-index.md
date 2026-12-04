# GCP & Azure for AWS Engineers: Knowledge Base

Audience: a backend engineer who already knows AWS (S3, EC2, Secrets Manager, API Gateway, RDS, Athena, Data Firehose, plus Python/Django/Postgres/Redis/Celery/Docker). Goal: learn the GCP and Azure equivalents fast, then deploy a real project on both.

## How to use this KB
1. Read `01-service-mapping.md` first. It is the Rosetta stone.
2. Read `02-core-concepts.md`. The biggest mistakes come from assuming AWS's account/IAM/VPC model carries over.
3. Go through the topic docs (03 to 08) as reference when you build.
4. Use `09-django-deployment-playbook.md` when you start the real project.
5. Follow `10-study-plan-and-labs.md` for the order of hands-on work.
6. `11-gotchas-and-faq.md` lists the traps to expect.

## Doc list
| File | Contents |
|---|---|
| 01-service-mapping.md | AWS to GCP to Azure table, by category |
| 02-core-concepts.md | Resource hierarchy, identity, regions, networking model, billing, CLIs |
| 03-storage-and-databases.md | S3, RDS, DynamoDB, ElastiCache equivalents |
| 04-compute-and-containers.md | EC2, Lambda, ECS/Fargate, EKS, Beanstalk equivalents |
| 05-security-iam-secrets.md | IAM, roles, Secrets Manager, KMS equivalents |
| 06-api-and-networking.md | API Gateway, load balancers, CDN, DNS, VPC |
| 07-data-analytics-streaming.md | Athena, Glue, Data Firehose, Kinesis, SQS/SNS equivalents |
| 08-devops-iac-observability.md | CLIs, IaC, CI/CD, logging/monitoring |
| 09-django-deployment-playbook.md | Deploy Django + Postgres + Redis + Celery on both clouds |
| 10-study-plan-and-labs.md | Week-by-week plan with labs and cost hygiene |
| 11-gotchas-and-faq.md | Traps, naming confusion, interview-style questions |

## Caveats
- Cloud products rename and deprecate often. Treat service names and CLI flags here as a starting point and confirm in the official docs (cloud.google.com/docs, learn.microsoft.com/azure) before relying on them.
- Pricing, free tiers, and quotas are intentionally not stated as facts here. Check the current pricing pages and set billing alerts before creating anything.
- Commands are illustrative; run `--help` to confirm flags.
