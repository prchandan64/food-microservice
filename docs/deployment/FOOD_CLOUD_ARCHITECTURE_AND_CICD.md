# Campus Food Microservice — Cloud Architecture & CI/CD Specification
**Owner:** Teammate 2 (Food Microservice) | **Branch:** `feature/food-service` | **Budget:** Strictly ₹0

---

## 1. Zero-Cost Cloud Architecture (AWS Free Tier EC2 + Docker Compose + Caddy + DuckDNS)

This architecture avoids paid managed AWS services (ALB ~$18/mo, RDS ~$15/mo, NAT Gateway ~$32/mo, Fargate ~$15/mo) and runs the entire Food Microservice stack on a **single 12-month Free Tier EC2 instance** (`t2.micro` or `t3.micro`, 1 vCPU, 1 GB RAM + 2 GB swap, 20 GB `gp3` EBS) with automatic Let's Encrypt HTTPS via **Caddy** and free dynamic DNS via **DuckDNS**.

```mermaid
flowchart TD
    User["Student / Vendor / Admin Browser"] -->|HTTPS :443 / HTTP :80| DuckDNS["DuckDNS Free DNS<br/>campus-food.duckdns.org"]
    DuckDNS -->|Resolves to EC2 Public IP| SG["AWS Security Group (campus-food-sg)<br/>Inbound: 80, 443 (0.0.0.0/0), 22 (My IP Only)"]

    subgraph EC2["AWS EC2 Free Tier (Ubuntu 22.04 | t2.micro / t3.micro | 20 GB gp3 EBS)"]
        subgraph DockerNet["Docker Bridge Network (food-network)"]
            Caddy["Caddy 2 Reverse Proxy<br/>Automatic Let's Encrypt TLS 1.3<br/>Ports 80 & 443"]
            Frontend["food-frontend<br/>Nginx + React 18 Vite SPA<br/>Port 80 (Internal)"]
            Backend["food-backend<br/>FastAPI + Uvicorn (Non-Root)<br/>Port 8001 (Internal)"]
            Postgres[("food-postgres<br/>PostgreSQL 16 Alpine<br/>13 Normalized Tables")]
        end
        EBS_Vol[("Persistent Docker Volumes<br/>food_postgres_data + caddy_data")]
    end

    SG --> Caddy
    Caddy -->|"/api/v1/food/*, /health*, /docs*"| Backend
    Caddy -->|"/* (SPA Routes & Static Assets)"| Frontend
    Backend -->|SQLAlchemy + Alembic| Postgres
    Postgres -.->|Mounted Volume| EBS_Vol
    Caddy -.->|TLS Certs Volume| EBS_Vol
```

---

## 2. CI/CD Workflow Diagram (`.github/workflows/food-cd.yml`)

Runs within **GitHub Actions Free Tier** (2,000 minutes/month on private repos; unlimited on public repos) and **Docker Hub Free Tier** (unlimited public repositories).

```mermaid
flowchart LR
    Trigger["Push to feature/food-service<br/>or PR to main"] --> Job1["Job 1: food-backend-test<br/>Python 3.11 + PostgreSQL 16<br/>Alembic upgrade head<br/>Pytest (17/17 tests)"]
    Trigger --> Job2["Job 2: frontend-build<br/>Node.js 20<br/>npm ci + tsc -b + vite build"]

    Job1 --> Gate{"All Tests & Build<br/>Passed?"}
    Job2 --> Gate

    Gate -->|Yes, on push| Job3["Job 3: docker-publish<br/>Docker Buildx + GHA Cache<br/>Push campus-food-backend<br/>Push campus-food-frontend<br/>to Docker Hub"]
    Gate -->|No| Fail["Pipeline Blocked<br/>(Zero Cloud Changes)"]

    Job3 -->|If EC2_DEPLOY_ENABLED=true| Job4["Job 4: deploy-ec2<br/>SSH to EC2 (/opt/campus-food)<br/>docker compose pull & up -d<br/>Verify GET /health/readiness"]
```

---

## 3. Genuinely ₹0 AWS Deployment Options

| Option | AWS Service | Free Tier Limit | ₹0 Risk Assessment |
| :--- | :--- | :--- | :--- |
| **1. Single EC2 + Docker Compose + Caddy (Selected)** | EC2 (`t2.micro` / `t3.micro`) + EBS (`gp3`) | 750 hrs/mo (12 months) + 30 GB EBS + 100 GB egress | **Best ₹0 fit** if account is within 12-month Free Tier. Avoids ALB, RDS, NAT Gateway, and ECR charges. |
| **2. AWS Lightsail** | Lightsail Container/VM | Only 3 months free on select bundles | **Not recommended** after 3-month trial. |
| **3. ECS Fargate + ALB + RDS** | ECS + ALB + RDS | RDS 750 hrs (`db.t4g.micro`), **NO free tier for ALB or Fargate** | **Will incur ₹2,500–₹4,000/month** immediately. Do NOT use for ₹0 budget. |

> [!WARNING]
> **AWS 12-Month Free Tier Expiry:** If your personal AWS account is older than 12 months, EC2 `t2.micro`/`t3.micro` is **no longer free** (~₹700–₹850/month). Check **AWS Billing & Cost Management -> Free Tier** before launching any EC2 instance.

---

## 4. Free Alternative Cloud Hosting (If AWS Free Tier Is Unavailable)

If your AWS account is past the 12-month Free Tier window, use these **genuinely ₹0 (no credit card / Always Free)** alternatives:

| Component | Recommended ₹0 Platform | Free Allowance | Notes |
| :--- | :--- | :--- | :--- |
| **Full Docker Stack (VM)** | **Oracle Cloud Infrastructure (OCI) Always Free** | 2x AMD `VM.Standard.E2.1.Micro` (1 GB RAM each) + up to 4x Ampere ARM OCPUs (24 GB RAM) + 200 GB Block Volume | **Always Free (never expires)**. Runs the exact same `docker-compose.food.prod.yml` + Caddy + DuckDNS setup! |
| **Frontend SPA** | **Cloudflare Pages** or **Vercel** | Unlimited static bandwidth (Cloudflare Pages) | Deploy `frontend/dist` with zero server cost. |
| **FastAPI Backend** | **Render Free Web Service** or **Koyeb** | 750 free instance hrs/mo (Render); 1 nano service (Koyeb) | Note: Render free tier sleeps after 15 min inactivity (cold start ~30s). |
| **PostgreSQL 16 DB** | **Neon** or **Supabase** | 0.5 GB storage, 100 compute hrs/mo (Neon); 500 MB (Supabase) | Managed PostgreSQL 16 with SSL (`DATABASE_URL` drop-in). |
