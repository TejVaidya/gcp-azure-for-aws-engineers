# 06. API Gateway, Load Balancing, CDN, DNS, VPC

## API management
| | AWS API Gateway | GCP | Azure |
|---|---|---|---|
| Lightweight managed gateway | REST / HTTP API | **API Gateway** (OpenAPI-based, routes to Cloud Run / Functions / App Engine) | **API Management (APIM)** |
| Full lifecycle (portal, products, monetization) | (partly) | **Apigee** | APIM (Developer portal, products, subscriptions) |
| Auth | IAM, Cognito, Lambda authorizer, API keys | API keys, Firebase/Auth0 JWT, service account; Apigee policies | Entra JWT validation, subscription keys, OAuth policies, client certs |
| Throttling | Usage plans | Quotas in OpenAPI config; Apigee spike arrest | `rate-limit` / `quota` policies |
| Transformation | Mapping templates | Limited in API Gateway; rich in Apigee | Policy XML (set-header, rewrite-uri, set-body, etc.) |
| Pricing shape | Per request | Per call (API Gateway); Apigee has tiers | Tiers (Consumption, Developer, Basic, Standard, Premium, v2 tiers) |

Practical notes:
- **GCP API Gateway** is the closest simple analogue: you upload an OpenAPI 2.0 spec with `x-google-backend` pointing to your backend, create an API Config, then a Gateway. It is intentionally lean. For rich policies, use Apigee.
- Often you do not need a gateway on GCP: Cloud Run has built-in HTTPS and IAM auth, and a global external Application Load Balancer can add Cloud Armor and CDN.
- **Azure APIM** is feature-rich; policies are XML pipelines (inbound, backend, outbound, on-error). Consumption tier is serverless, others have fixed capacity. Provisioning classic tiers can take a long time (tens of minutes).
- To expose private backends via APIM, use VNet integration (internal or external mode).

APIM policy example (rate limit + JWT validation):
```xml
<inbound>
  <base />
  <validate-jwt header-name="Authorization" failed-validation-httpcode="401">
    <openid-config url="https://login.microsoftonline.com/{tenant}/v2.0/.well-known/openid-configuration" />
    <audiences><audience>api://my-api</audience></audiences>
  </validate-jwt>
  <rate-limit calls="100" renewal-period="60" />
</inbound>
```

## Load balancing
| AWS | GCP | Azure |
|---|---|---|
| ALB (L7, regional) | Regional external/internal Application LB | Application Gateway (regional L7, WAF option) |
| ALB multi-region via CloudFront/Global Accelerator | Global external Application LB (single anycast IP, global) | Front Door (global L7, CDN, WAF) |
| NLB (L4) | Network Load Balancer (passthrough/proxy) | Azure Load Balancer (L4) |
| Target group | Backend service / NEG (network endpoint group) | Backend pool |
| Health checks | Health checks | Health probes |
| Traffic Manager like routing (Route 53 policies) | Cloud DNS routing policies / global LB | Traffic Manager (DNS-based) |

GCP quirk: a global external Application LB is composed of forwarding rule, target proxy, URL map, backend service, and health check, all separate resources (console wizard hides this; Terraform does not).

## CDN
- CloudFront maps to Cloud CDN (enabled on LB backend services or buckets) and Azure Front Door (also gives global routing and WAF) or Azure CDN.

## DNS
- Route 53 maps to Cloud DNS (public/private zones) and Azure DNS (public zones) + Azure Private DNS zones (needed for Private Endpoints).
- Domain registration: Cloud Domains (GCP) / App Service Domains (Azure), or use any registrar.

## VPC / VNet building blocks
| Piece | AWS | GCP | Azure |
|---|---|---|---|
| Network | VPC (regional) | VPC (global) | VNet (regional) |
| Subnet | per AZ | regional | spans zones in a region |
| Route table | Route table | Routes (VPC-level) | Route tables (UDR) |
| Firewall | SG (stateful, on ENI), NACL | VPC firewall rules (stateful, tag/SA targets) | NSG (stateful, subnet/NIC) |
| Internet egress | IGW + NAT GW | Default internet route + Cloud NAT for private VMs | Default outbound (being phased out for new VNets) + NAT Gateway |
| Peering | VPC peering | VPC peering / shared VPC | VNet peering / Virtual WAN |
| Private service access | VPC endpoints / PrivateLink | Private Google Access / Private Service Connect / private services access | Service endpoints / Private Link (Private Endpoint) |
| Hybrid | VPN / Direct Connect | Cloud VPN / Interconnect | VPN Gateway / ExpressRoute |
| Shared network across accounts | RAM shared subnets | **Shared VPC** | Hub-spoke with peering / Virtual WAN |

Tip: you can learn a lot of GCP networking just by creating a custom-mode VPC with one subnet in `asia-south1` and deploying a VM and a Cloud NAT.

## Serverless to private DB connectivity
- Cloud Run to Cloud SQL: built-in Cloud SQL connection (Unix socket) or private IP via Direct VPC egress / VPC connector.
- Container Apps to Azure Postgres Flexible Server: place the Container Apps environment in a VNet and use private access / private endpoint, or allow via firewall rules for a simple dev setup.
