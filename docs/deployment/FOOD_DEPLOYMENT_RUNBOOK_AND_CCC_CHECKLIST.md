# Campus Food Microservice — Deployment Runbook & CCC Presentation Checklist
**Owner:** Teammate 2 | **Branch:** `feature/food-service` | **Strict Budget:** ₹0

---

## 1. Phase 1: AWS CLI Authentication & Account Verification

AWS CLI v2 (`aws-cli/2.42.2`) is installed at `C:\Program Files\Amazon\AWSCLIV2\aws.exe`.

1. **Verify current caller identity**:
   ```powershell
   aws sts get-caller-identity
   ```
2. **If you need to switch to your personal AWS IAM user** (never use root keys):
   ```powershell
   aws configure
   # AWS Access Key ID: <your IAM user key>
   # AWS Secret Access Key: <your IAM user secret>
   # Default region name: ap-south-1
   # Default output format: json
   ```
3. **Check Free Tier & Credits (Read-Only)**:
   - Open **AWS Console -> Billing and Cost Management -> Free Tier** and **Credits**.
   - Set a **Zero-Spend Budget Alert** (`AWS Budgets -> Create budget -> Zero spend budget`) with your email so you are alerted immediately if any charge exceeds $0.01.

---

## 2. Phase 3: Local Docker & Docker Hub Commands

All Food deployment assets live in `infrastructure/food-deploy/`:
- [docker-compose.food.prod.yml](file:///C:/Users/Prcha/Downloads/student-mobility-lifestyle-platform-official/infrastructure/food-deploy/docker-compose.food.prod.yml)
- [Caddyfile](file:///C:/Users/Prcha/Downloads/student-mobility-lifestyle-platform-official/infrastructure/food-deploy/Caddyfile)
- [.env.food.example](file:///C:/Users/Prcha/Downloads/student-mobility-lifestyle-platform-official/infrastructure/food-deploy/.env.food.example)
- [services/food/Dockerfile](file:///C:/Users/Prcha/Downloads/student-mobility-lifestyle-platform-official/services/food/Dockerfile)

### Publish to Docker Hub (Free Public Repo)
```powershell
docker login
.\infrastructure\food-deploy\docker-hub-publish.ps1 -DockerHubUsername "<your-dockerhub-user>" -ImageTag "latest"
```

---

## 3. Phase 4: EC2 + DuckDNS + Caddy HTTPS Deployment Runbook

> [!IMPORTANT]
> **Do NOT run `aws-ec2-provision.sh` until you confirm your AWS account is within the 12-month Free Tier.**

1. **Create Free DuckDNS Subdomain**:
   - Sign in at `https://www.duckdns.org` (GitHub/Google login, ₹0).
   - Create a subdomain (e.g., `campus-food-teammate2.duckdns.org`) and copy your token.
2. **Provision Free-Tier EC2 (`t2.micro` / `t3.micro`, 20 GB `gp3`)**:
   ```bash
   MY_IP_CIDR="$(curl -s https://checkip.amazonaws.com)/32" \
   AWS_REGION="ap-south-1" \
   bash infrastructure/food-deploy/aws-ec2-provision.sh
   ```
3. **Point DuckDNS to EC2 Public IP** and copy `infrastructure/food-deploy/` to `/opt/campus-food` on EC2.
4. **Configure `.env` on EC2**:
   ```bash
   cp .env.food.example .env
   # Set DOMAIN_NAME=campus-food-teammate2.duckdns.org
   # Set strong POSTGRES_PASSWORD and SECRET_KEY
   # Set BACKEND_CORS_ORIGINS=["https://campus-food-teammate2.duckdns.org"]
   ```
5. **Start Production Stack**:
   ```bash
   docker compose -f docker-compose.food.prod.yml up -d
   ```
   Caddy automatically provisions and renews Let's Encrypt TLS certificates for `https://<your-subdomain>.duckdns.org`.
6. **Configure GitHub Actions Secrets & Variables** (for `.github/workflows/food-cd.yml`):
   - **Variables**: `DOCKERHUB_USERNAME`, `DOMAIN_NAME`, `EC2_DEPLOY_ENABLED` (`true` when EC2 is ready)
   - **Secrets**: `DOCKERHUB_TOKEN`, `EC2_HOST`, `EC2_USER` (`ubuntu`), `EC2_SSH_KEY`

---

## 4. CCC Presentation Screenshot Checklist

Capture these screenshots for your CCC evaluation slides:

1. **Git Branch & Clean Status**: Terminal showing `git branch` on `feature/food-service`.
2. **Backend Automated Tests**: `pytest services/food/tests -v` showing `17 passed`.
3. **Frontend Production Build**: `npm run build` showing `tsc -b && vite build` succeeding with `dist/` bundle.
4. **Docker Compose Running Locally**: `docker compose -f infrastructure/food-deploy/docker-compose.food.prod.yml ps` showing `food-postgres`, `food-backend`, `food-frontend`, and `food-caddy` all `Up (healthy)`.
5. **Food API Swagger Docs**: Browser at `http://localhost/docs` (proxied through Caddy) showing all Food microservice endpoints.
6. **Health & Readiness JSON**: Browser/curl at `http://localhost/health` showing `"status": "UP"` and `"database": "HEALTHY"`.
7. **Live Food Frontend UI**: Browser at `http://localhost/food` (and Restaurant Detail, Cart/Checkout, Vendor Portal) showing seeded Vidyashilp University campus restaurants.
8. **GitHub Actions CI/CD**: GitHub Actions tab showing `Food Microservice CI/CD` (`food-backend-test`, `frontend-build`, `docker-publish`) green.
9. **AWS Free Tier & Zero-Spend Budget** *(if deploying to AWS)*: AWS Billing -> Free Tier usage + Zero-Spend Budget alert confirmation.
10. **Live HTTPS Endpoint** *(once deployed)*: Browser at `https://<subdomain>.duckdns.org` showing valid Let's Encrypt padlock.
