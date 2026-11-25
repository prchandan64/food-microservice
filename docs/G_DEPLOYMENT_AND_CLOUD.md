# Software Architecture & Design (SAD) — Deployment, Orchestration & Cloud Strategy

## 1. Local Containerized Orchestration (Docker Compose)

The Food microservice is fully containerized and orchestrated alongside the existing platform services via `docker-compose.yml`.

### Docker Compose Architecture
```
                                        +------------------------------+
                                        |      Client Web Browser      |
                                        |     http://localhost:3000    |
                                        +------------------------------+
                                                       |
                                                       v
+---------------------------------------------------------------------------------------------------------------+
|                                            DOCKER COMPOSE TOPOLOGY                                            |
|                                                                                                               |
|  +-------------------------------------+                                                                      |
|  |           frontend                  |                                                                      |
|  |     (Nginx Reverse Proxy)           |                                                                      |
|  |  - Serves compiled React assets     |                                                                      |
|  |  - Proxies /api/v1/transport/ -> :8000                                                                     |
|  |  - Proxies /api/v1/food/      -> :8001                                                                     |
|  +-------------------------------------+                                                                      |
|                  |                                               |                                            |
|                  | (HTTP :8000)                                  | (HTTP :8001)                               |
|                  v                                               v                                            |
|  +-------------------------------+             +----------------------------------+                           |
|  |    transportation-backend     |             |           food-backend           |                           |
|  |       (FastAPI on :8000)      | <...........|        (FastAPI on :8001)        |                           |
|  +-------------------------------+ (Resilient) +----------------------------------+                           |
|                  |                                               |                                            |
|                  v (TCP :5432)                                   v (TCP :5432 internal / :5433 host)          |
|  +-------------------------------+             +----------------------------------+                           |
|  |       transit-postgres        |             |          food-postgres           |                           |
|  |  (DB: transit_db on :5432)    |             |    (DB: food_db on :5433)        |                           |
|  |   Volume: postgres_data       |             |   Volume: food_postgres_data     |                           |
|  +-------------------------------+             +----------------------------------+                           |
+---------------------------------------------------------------------------------------------------------------+
```

### Docker Compose Configuration for Food Microservice
```yaml
  food-postgres:
    image: postgres:15-alpine
    container_name: campus-food-postgres
    restart: unless-stopped
    environment:
      POSTGRES_USER: ${FOOD_DB_USER:-campus_user}
      POSTGRES_PASSWORD: ${FOOD_DB_PASSWORD:-campus_password_secure_2026}
      POSTGRES_DB: ${FOOD_DB_NAME:-food_db}
    ports:
      - "5433:5432"
    volumes:
      - food_postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${FOOD_DB_USER:-campus_user} -d ${FOOD_DB_NAME:-food_db}"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - app-network

  food-backend:
    build:
      context: ./services/food
      dockerfile: Dockerfile
    container_name: campus-food-backend
    restart: unless-stopped
    ports:
      - "8001:8001"
    environment:
      - DATABASE_URL=postgresql://${FOOD_DB_USER:-campus_user}:${FOOD_DB_PASSWORD:-campus_password_secure_2026}@food-postgres:5432/${FOOD_DB_NAME:-food_db}
      - JWT_SECRET_KEY=${JWT_SECRET_KEY:-dev_insecure_super_secret_jwt_key_change_in_production_2026}
      - TRANSPORTATION_SERVICE_URL=http://transportation-backend:8000
      - ENVIRONMENT=development
    depends_on:
      food-postgres:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8001/health/readiness"]
      interval: 15s
      timeout: 5s
      retries: 3
    networks:
      - app-network
```

### Critical Operational Safeguards
1. **Port Isolation**: Food PostgreSQL maps container port `5432` to host port `5433`. This avoids port collisions with Transportation PostgreSQL running on host port `5432`.
2. **Dedicated Persistent Volume**: `food_postgres_data` isolates Food records from Transportation's `postgres_data`.
3. **Healthcheck-Driven Startup**: `food-backend` initiates only after `food-postgres` passes `pg_isready` probe checks.

---

## 2. Multi-Stage Dockerfile Design

The Food backend Dockerfile (`services/food/Dockerfile`) uses a minimal `python:3.11-slim` base image:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8001

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:8001/health/liveness || exit 1

CMD ["sh", "-c", "alembic upgrade head && python -m app.main"]
```
On startup, container lifespan executes `alembic upgrade head` and seeds core restaurant data idempotently before accepting incoming traffic.

---

## 3. Reverse Proxy & Routing Integration

### Nginx Production Proxy (`frontend/nginx.conf`)
```nginx
location /api/v1/food/ {
    proxy_pass http://food-backend:8001/api/v1/food/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

### Vite Development Proxy (`frontend/vite.config.ts`)
```typescript
server: {
  proxy: {
    '/api/v1/food': {
      target: 'http://localhost:8001',
      changeOrigin: true,
      secure: false,
    },
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
      secure: false,
    },
  },
}
```

---

## 4. Production Cloud Deployment Strategy (AWS)

For full university production scale serving 10,000+ active students, the Food Microservice is designed for deployment on Amazon Web Services (AWS):

```
                                  +-----------------------+
                                  | Amazon CloudFront CDN | (SSL / Edge Caching)
                                  +-----------------------+
                                              |
                                              v
                              +-------------------------------+
                              | Application Load Balancer(ALB)|
                              | Path: /api/v1/food/*          |
                              +-------------------------------+
                                              |
                                              v
                        +-------------------------------------------+
                        |           AWS ECS Fargate Cluster         |
                        |      (Private Subnets across 2 AZs)       |
                        |  +-----------------++-----------------+   |
                        |  | Task Replica 1  || Task Replica 2  |   |
                        |  |  (0.5 vCPU / 1G)||  (0.5 vCPU / 1G)|   |
                        |  +-----------------++-----------------+   |
                        +-------------------------------------------+
                                              |
                                              v
                        +-------------------------------------------+
                        |      Amazon RDS Multi-AZ PostgreSQL       |
                        |            (db.t4g.small / 50GB)          |
                        |       Private Subnet / Encrypted EBS      |
                        +-------------------------------------------+
```

### AWS Infrastructure Components
1. **Compute**: AWS ECS with Fargate launch type running autoscaled container tasks (min 2, max 10 based on CPU > 70% or Request Count Per Target > 500).
2. **Database**: Amazon RDS for PostgreSQL (db.t4g.small, Multi-AZ) with automated automated daily snapshots and KMS encryption.
3. **Secrets Management**: AWS Secrets Manager storing database credentials and JWT secret keys, dynamically injected at container task launch.
4. **Monitoring & Observability**: Amazon CloudWatch Container Insights logging application logs and forwarding high error rates to AWS SNS alerts.

---

## 5. Production Cloud Monthly Cost Estimate

| AWS Service Component | Provisioned Specs | Monthly Cost (USD) |
| :--- | :--- | :--- |
| **AWS ECS Fargate (2 Tasks)** | 0.5 vCPU, 1.0 GB RAM per task (730 hrs/mo) | \$36.50 |
| **Amazon RDS PostgreSQL** | db.t4g.small (Single AZ + 50GB gp3 storage) | \$32.80 |
| **Application Load Balancer** | Shared ALB across campus services (1 LCU) | \$18.25 |
| **Amazon CloudFront** | Outbound data transfer (~100 GB/month) | \$8.50 |
| **AWS Secrets Manager** | 2 secret keys + API calls | \$1.00 |
| **Amazon CloudWatch Logs** | 10 GB ingested log retention | \$5.00 |
| **Total Estimated Cloud Cost** | **Production-Ready Campus Microservice** | **\$102.05 / month** |
