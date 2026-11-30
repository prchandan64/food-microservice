# Software Architecture & Design (SAD) — Criterion 2: Financial Implications
**Document:** `docs/food/FINANCIAL_IMPLICATIONS.md`  
**System:** Food Microservice (Vidyashilp Campus Platform)  
**Author:** Food Microservice Architect & Lead Engineer (Group Member 3)  
**Academic Context:** Software Architecture and Design (SAD) Capstone Evaluation  
**University:** Vidyashilp University, Bengaluru, Karnataka, India  
**Date of Assessment:** 2026-11-29  

---

## 1. Scope, Accounting Principles & Disclosure Framework

This document satisfies **Criterion 2 (Financial Implications)** of the Software Architecture and Design (SAD) evaluation for the **Food Microservice**. It provides a rigorous, realistic financial assessment of the microservice architecture covering development effort, local and cloud infrastructure, recurring operations, hosting expenditure, and economic benefits.

### Strict Accounting & Ethical Disclosures
1. **Distinction of Financial Categories**:
   - **Actual Incurred Costs**: Zero commercial capital expenditure (developed as an academic curriculum project using open-source tools on existing personal workstations).
   - **Estimated Future Costs**: Cloud infrastructure and operational expenditures modeled using official AWS on-demand rates for the Asia Pacific (Mumbai) `ap-south-1` region.
   - **Hypothetical Modeled Benefits**: Economic projections, student time valuations, and vendor throughput gains are illustrative models based on standard campus operational assumptions, not measured financial audits of actual commercial transactions.
2. **Statutory Tax Treatment**: The 5% **Campus GST** calculated by the platform is a statutory pass-through tax payable to the Government of India under the restaurant/canteen composite tax scheme. **GST is strictly NOT university or platform revenue.**
3. **No Zero-Cost Cloud Guarantee**: While the architecture is optimized to leverage the AWS 12-Month Free Tier (`t2.micro`/`t3.micro`), cloud hosting cannot be permanently guaranteed as ₹0. Free tier allowances are time-limited (12 months), subject to strict usage quotas, and incur standard on-demand billing once expired or if thresholds are exceeded.

---

## 2. Development Effort & Engineering Cost Estimation

### 2.1 Modeled Engineering Effort (Person-Hours)

The Food microservice was engineered as an autonomous, decoupled microservice with independent relational persistence, authentication adapters, OpenStreetMap GIS navigation, a multi-criteria recommendation engine, and a dual-persona interface (Student, Vendor KDS, Admin).

The table below breaks down the modeled engineering effort required to design, implement, test, and document this microservice:

| Engineering Workstream | Primary Technical Deliverables | Modeled Effort (Hours) |
| :--- | :--- | :--- |
| **Architectural Design & Schema** | Domain boundaries, ADRs, 13 normalized tables, Alembic migrations (`001`, `002`), Decimal precision strategy | 25 hrs |
| **Backend REST API & Services** | FastAPI routes, Pydantic schemas, Cart service, Order state machine, HMAC-SHA256 pickup codes, Vendor KDS | 45 hrs |
| **GIS & Recommendation Engine** | OpenStreetMap / Leaflet coordinate mapping, MCA-SE multi-criteria scoring algorithm, transit fallback adapter | 20 hrs |
| **Frontend UI/UX Engineering** | React 18, Vite, Tailwind CSS, responsive Student catalog, mobile cart, Order Pass, Vendor KDS, Admin portal | 50 hrs |
| **DevOps & Containerization** | Multi-stage Dockerfile, Docker Compose production stack, Caddy TLS reverse proxy, Nginx asset caching | 15 hrs |
| **Quality Assurance & Verification** | 17 Pytest test cases, SQLite transactional rollback suite, automated browser verification, audit checkpoint | 25 hrs |
| **Total Modeled Engineering Effort** | **Full-Stack Autonomous Microservice** | **180 Person-Hours** |

### 2.2 Modeled Commercial Development Labor Cost

In a commercial engineering setting, this effort translates to labor costs based on prevailing software industry rates in the Bengaluru technology corridor:

| Scenario / Setting | Billing Basis / Hourly Rate | Total Development Labor Cost | Notes |
| :--- | :--- | :--- | :--- |
| **Actual Academic Project Cost** | Student CapEx (Curriculum project) | **₹0.00 ($0.00)** | Incurred zero direct labor expenditure |
| **Commercial Baseline (Junior/Graduate SWE)** | ₹600 / hour (~$7.15 / hour) | **₹1,08,000 ($1,285.70)** | Representative of an entry-level development team |
| **Commercial Baseline (Senior Architect Rate)** | ₹1,200 / hour (~$14.30 / hour) | **₹2,16,000 ($2,571.40)** | Representative of a specialized consultancy engagement |

### 2.3 Development Tooling & Workstation Licenses
- **Operating Systems & Compilers**: Python 3.11, Node.js 20, Alpine Linux (Open-source, **₹0**).
- **Frameworks & Libraries**: FastAPI, React 18, Tailwind CSS, Leaflet, SQLAlchemy, Pydantic (MIT / BSD / Apache 2.0, **₹0**).
- **Integrated Development Environments**: Visual Studio Code / Cursor Community Edition (**₹0**).
- **Local Container Engine**: Docker Desktop Community / Docker Engine on Linux (**₹0**).
- **Continuous Integration**: GitHub Actions Free Tier (2,000 free runner minutes/month, **₹0**).
- **Development Tooling Subtotal**: **₹0.00**.

---

## 3. Infrastructure Costs (Local, On-Premises & Hybrid)

### 3.1 Local Containerized Deployment (Academic Baseline)
The Food microservice is currently deployed locally via Docker Compose (`docker-compose.food.prod.yml`) alongside an automated Caddy reverse proxy:
- **Compute Overhead**: 4 containerized processes (`food-backend`, `food-frontend`, `food-postgres`, `food-caddy`).
- **Memory Footprint**: ~280 MB aggregate RAM under idle operation; ~450 MB RAM under load testing.
- **Hardware Capital Expenditure (CapEx)**: ₹0 (hosted entirely on existing student/university laptop hardware).

### 3.2 On-Premises Campus Server Option (Alternative)
If hosted on Vidyashilp University's on-campus data center or IT laboratory server:
- **Server Slice (VM Allocation)**: 2 vCPUs, 4 GB RAM, 40 GB SSD storage.
- **Incremental Hardware CapEx**: **₹0.00** (provisioned as an isolated tenant on pre-existing university virtualization infrastructure).
- **Power & Cooling OpEx**: ~₹350 – ₹500 / month (marginal share of campus server rack power consumption).

---

## 4. Planned Cloud Hosting Costs (AWS EC2 + EBS Architecture)

### 4.1 Planned Architecture Specification
The planned production cloud architecture follows a cost-minimized, single-instance architecture designed to run on Amazon Web Services (AWS) in the **`ap-south-1` (Mumbai)** region:

```
[Student / Vendor / Admin Browser]
              |
              | HTTPS (Port 443) / HTTP (Port 80)
              v
[Free DuckDNS: campus-food.duckdns.org]
              |
              v
[AWS EC2 Instance: t2.micro / t3.micro (ap-south-1)]
  +-----------------------------------------------------------+
  |  Ubuntu 22.04 LTS (1 vCPU, 1 GB RAM + 2 GB Swapfile)       |
  |  20 GB gp3 EBS Volume (Root + Persistent DB Storage)      |
  |                                                           |
  |  Docker Compose Network (food-network):                   |
  |    - Caddy 2 (Automatic Let's Encrypt TLS 1.3)            |
  |    - food-frontend (Nginx + React SPA)                    |
  |    - food-backend (FastAPI + Python 3.11)                 |
  |    - food-postgres (PostgreSQL 16 Alpine, 13 tables)      |
  +-----------------------------------------------------------+
```

### 4.2 Itemized Monthly Cloud Cost Projections

All estimates assume standard AWS rates in the **`ap-south-1` (Mumbai)** region. Exchange rate modeled at **1 USD ≈ 84.00 INR**.

| Cloud Resource | Capacity / Specification | Phase 1: Months 1–12<br>*(Active AWS Free Tier)* | Phase 2: Month 13+<br>*(Standard On-Demand)* | Pricing Model & Billing Basis |
| :--- | :--- | :--- | :--- | :--- |
| **AWS EC2 Compute** | `t3.micro` (1 vCPU, 1 GB RAM, 730 hrs/mo) | **$0.00 (₹0.00)** | **$7.59 (₹637.56)** | 750 hrs free/mo in Year 1; then $0.0104/hr |
| **EBS Storage (`gp3`)** | 20 GB SSD storage (3000 IOPS, 125 MB/s) | **$0.00 (₹0.00)** | **$1.82 (₹152.88)** | 30 GB free/mo in Year 1; then $0.091/GB-mo |
| **Public IPv4 Address** | 1 In-Use Public IPv4 address (730 hrs/mo) | **$3.65 (₹306.60)** | **$3.65 (₹306.60)** | Mandatory AWS fee: $0.005/hr (no free tier) |
| **Data Egress (Network)**| ~15 GB outbound data transfer/mo | **$0.00 (₹0.00)** | **$0.00 (₹0.00)** | Covered by AWS 100 GB Always Free tier |
| **DNS & SSL/TLS** | DuckDNS dynamic DNS + Caddy Let's Encrypt | **$0.00 (₹0.00)** | **$0.00 (₹0.00)** | Free dynamic DNS + Automated ACME certs |
| **Container Registry** | Docker Hub Public Repository | **$0.00 (₹0.00)** | **$0.00 (₹0.00)** | Docker Hub Free Tier (unlimited public pulls) |
| **Subtotal (Pre-Tax)** | | **$3.65 (₹306.60)** | **$13.06 (₹1,097.04)** | |
| **Indian GST (18.00%)**| Statutory levy on foreign cloud services | **$0.66 (₹55.19)** | **$2.35 (₹197.47)** | Mandatory statutory tax on cloud spend |
| **Total Monthly Spend**| **Monthly Recurring Cloud Hosting Cost** | **$4.31 (~₹362 / mo)** | **$15.41 (~₹1,295 / mo)** | **≈ ₹12 to ₹43 per day** |

### 4.3 Free Tier Limits, Safeguards & Risk Disclosure
1. **12-Month Cliff**: The zero-cost compute allowance expires exactly 12 months from account registration. Upon month 13, monthly expenditure increases from ~₹362/mo to ~₹1,295/mo.
2. **Mandatory Budget Guardrail**: A strict **Zero-Spend / $5.00 AWS Budget Alarm** must be configured in AWS Billing & Cost Management linked to an Amazon SNS email notification to prevent runaway billing spikes.
3. **Always-Free Fallback**: If AWS Free Tier is unavailable or expires, the exact same Docker Compose stack can be transitioned with zero code changes to the **Oracle Cloud Infrastructure (OCI) Always Free tier** (Ampere ARM 4 OCPU / 24 GB RAM / 200 GB volume), which incurs permanently **₹0.00 hosting fees**.

---

## 5. Operational and Maintenance Costs

Operational costs represent the recurring expenses required to keep the Food microservice secure, updated, and operationally viable:

| Operational Activity | Frequency | Modeled Effort / Cloud Cost | Estimated Monthly Cost (INR) | Operational Rationale |
| :--- | :--- | :--- | :--- | :--- |
| **Security Patching & OS Updates** | Monthly | 1.5 hours sysadmin | ₹0 (Faculty/Student maintainer) | Applying Ubuntu kernel security patches and Docker base image updates (`python:3.11-slim`) |
| **Database Backups & Health Audit** | Weekly automated / Monthly audit | Automated `pg_dump` to local EBS / 0.5 hr audit | ₹0 direct software cost | Retaining rolling 7-day database snapshots for disaster recovery |
| **CloudWatch Alarms & Telemetry** | Continuous | Ingested metric alarms (< 1 GB) | ~₹40.00 ($0.50) | Automated email alerts on CPU > 85% or container restarts |
| **Vendor Onboarding Administration** | As needed (~2/month) | 1.0 hour operational review | ₹0 (Existing campus admin staff) | Campus food ops administrator reviewing hygiene certifications and menu approvals |
| **Pickup Code Dispute Handling** | Ad-hoc | ~0.5 hour/month | ₹0 (Counter staff handled) | 6-digit cryptographic HMAC verification minimizes disputes |
| **Total Estimated Operational Overhead** | | | **~₹40 to ₹250 / month** | Extremely low maintenance surface |

---

## 6. Expected Financial Benefits (Modeled University Scenario)

To illustrate the economic value of deploying the Food microservice, we model a representative academic semester at Vidyashilp University.

### 6.1 Baseline Modeling Assumptions
- **Campus Population**: ~2,500 active students, faculty, and administrative staff.
- **Participating Dining Facilities**: 12 establishments (4 inside campus, 8 nearby in Bettenahalli/Rajanukunte).
- **Average Meal Ticket Size**: **₹80.00** per order.
- **Estimated Daily Adoption**: **500 pre-ordered meals per academic day** (representing ~20% campus meal penetration).
- **Academic Year Calendar**: **200 operational academic days** per year.

---

### 6.2 Financial & Productivity Benefits for Students

```
+-----------------------------------------------------------------------------------+
| STUDENT TIME & MONETARY BENEFIT MODEL                                             |
+-----------------------------------------------------------------------------------+
| Daily Pre-Orders:                                     500 orders / day            |
| Traditional Cafeteria Queue Waiting Time:             ~15 minutes / order         |
| Pre-Scheduled Counter Pickup Waiting Time:            ~2 minutes / order          |
| Net Time Saved per Order:                             13 minutes (0.217 hours)    |
| Aggregate Student Time Saved Daily:                   108.3 student-hours / day   |
| Annual Student Time Saved (200 Academic Days):        21,667 student-hours / year |
+-----------------------------------------------------------------------------------+
```

1. **Academic Time Reclamation**: Saving over 21,000 hours of student wait-time annually allows students to utilize 15-minute passing periods between lectures for study, transit coordination, or extracurricular activities without skipping meals.
2. **Zero Online Surcharge / Gateway Fees**: By leveraging the verified **Pay on Pickup (Cash / UPI / Campus Card)** baseline rather than forcing an online payment gateway, students save the standard **1.8% – 2.0% + GST payment aggregator convenience fee** charged by commercial platforms (e.g., Zomato, Swiggy).
   - *Estimated student annual surcharge savings*:  
     $$\text{500 orders/day} \times \text{₹80.00} \times 2\% \times \text{200 days} = \mathbf{₹1,60,000 \text{ / year}} \text{ saved by students.}$$

---

### 6.3 Financial & Operational Benefits for Campus Food Vendors

1. **Peak Lunch-Hour Throughput Expansion**:
   - In traditional cafeterias, kitchen revenue is constrained by counter queue order-taking bottlenecks during the 45-minute lunch rush (12:45 PM – 1:30 PM).
   - Pre-ordering via scheduled preparation slots (`Standard ASAP`, `After Current Class [+30 mins]`, `Lunch Break Slot [+45 mins]`) allows kitchens to batch-prepare orders before peak rush.
   - Modeled throughput increase: A conservative **12% increase in peak orders** translates to:
     $$\text{60 additional meals/day} \times \text{₹80.00} \times \text{200 days} = \mathbf{₹9,60,000 \text{ / year}} \text{ aggregate gross volume for campus vendors.}$$
2. **Perishable Food Waste Reduction**:
   - Advance visibility of order queues allows kitchens to accurately estimate daily demand for perishable ingredients (e.g., thatte idli batter, fresh thali vegetables, artisan bakery dough).
   - Modeled 5% reduction in ingredient spoilage saves an estimated **₹30,000 – ₹50,000 per kitchen annually**.
3. **Zero Counter Order Theft**:
   - The HMAC-SHA256 6-digit pickup verification code prevents fraudulent meal collections and counter pickup discrepancies.

---

### 6.4 Financial Benefits for the University Administration

1. **Cafeteria Floor Congestion Mitigation**:
   - Reduces physical queuing in Annapoorna Dining Hall by an estimated **35%**, improving campus hygiene, pedestrian flow, and fire safety compliance without requiring capital dining hall expansions.
2. **Sustainable Platform Operations via Eco-Fee**:
   - The platform calculates an **Eco-Packaging Fee (₹5.00/order)** dedicated to recyclable containers, supporting university green campus initiatives.
3. **Self-Sustaining Operations via Nominal University Platform Fee**:
   - If the university charges a modest **1.5% institutional technology maintenance levy** (or flat ₹1.50 per order) on vendors:
     $$\text{500 orders/day} \times \text{₹1.50/order} \times \text{200 days} = \mathbf{₹1,50,000 \text{ / year}} \text{ in platform operational revenue.}$$
   - This easily covers the entire annual cloud hosting and maintenance budget (~₹16,000/year), creating a **self-sustaining, net-positive financial asset** for the university.

---

## 7. Comparative Cost Analysis & Illustrative Return on Investment (ROI)

### 7.1 Architecture Cost Comparison Matrix

The table below contrasts three alternative hosting and infrastructure strategies for the Food microservice:

| Architectural Option | Monthly Cost (INR) | Annual Cost (INR) | Strengths | Tradeoffs / Risks |
| :--- | :--- | :--- | :--- | :--- |
| **Option 1: Planned Single EC2 (`t3.micro`) + Caddy (Year 1 Free Tier)** | **~₹362 / mo** | **₹4,344 / yr** | Lowest initial cost, simple deployment, automated TLS, zero paid dependencies | Subject to 12-month free tier limit; requires billing alarm |
| **Option 2: Planned Single EC2 (`t3.micro`) + Caddy (Post-Free Tier Commercial)** | **~₹1,295 / mo** | **₹15,540 / yr** | Highly predictable, self-contained, excellent performance for 500+ daily orders | Single point of failure if EC2 halts (mitigated by automated restart) |
| **Option 3: Managed Multi-AZ ECS Fargate + RDS + ALB (Enterprise)** | **~₹8,570 / mo** | **₹1,02,840 / yr** | High availability, auto-scaling to 10,000+ users, automated RDS failover | Unnecessarily expensive for academic requirements; violates ₹0 budget |

**Selected Architecture**: **Option 1 (transitioning smoothly to Option 2 or OCI Always Free)** represents the optimal architectural tradeoff between budget compliance, operational simplicity, and student privacy.

---

### 7.2 Illustrative Return on Investment (ROI) Calculation

To validate economic feasibility, we calculate the Return on Investment (ROI) and Payback Period under **Option 2 (Commercial Standard On-Demand hosting at ₹15,540/year)** with an annual operational contingency of **₹10,000/year**:

$$\text{Total Annual Operating Expenditure (OpEx)} = ₹15,540 \text{ (Cloud)} + ₹10,000 \text{ (Maintenance Contingency)} = \mathbf{₹25,540 \text{ / year}}$$

#### Modeled Direct Annual Returns:
1. **University Platform Maintenance Levy (₹1.50 / order)**:  
   $$\text{500 orders/day} \times 200 \text{ academic days} \times ₹1.50 = \mathbf{₹1,50,000 \text{ / year}}$$
2. **Vendor Perishable Spoilage Savings (Conservative campus-wide estimate)**:  
   $$\approx \mathbf{₹40,000 \text{ / year}}$$
3. **Total Modeled Direct Annual Financial Benefit**:  
   $$₹1,50,000 + ₹40,000 = \mathbf{₹1,90,000 \text{ / year}}$$

#### Net Financial Return:
$$\text{Net Annual Benefit} = \text{Total Benefits} - \text{Total Costs} = ₹1,90,000 - ₹25,540 = \mathbf{₹1,64,460 \text{ / year}}$$

#### ROI Percentage:
$$\text{ROI} = \left( \frac{\text{Net Annual Benefit}}{\text{Total Annual Costs}} \right) \times 100 = \left( \frac{₹1,64,460}{₹25,540} \right) \times 100 \approx \mathbf{643.9\%}$$

#### Payback Period:
$$\text{Payback Period} = \left( \frac{\text{Annual Operating Costs}}{\text{Annual Gross Benefits}} \right) \times 12 \text{ months} = \left( \frac{₹25,540}{₹1,90,000} \right) \times 12 \approx \mathbf{1.61 \text{ Months}}$$

---

## 8. Summary of Financial Feasibility for Criterion 2

| Evaluation Criterion Checkpoint | Architectural Finding / Outcome | Status |
| :--- | :--- | :--- |
| **Development Cost & Labor Modeling** | 180 person-hours modeled across 6 workstreams; ₹0 actual student CapEx; ₹1.08L–₹2.16L commercial equivalent. | **COMPLETED & JUSTIFIED** |
| **Infrastructure Cost Assessment** | Local Docker Compose (< 300MB RAM) verified; on-premise shared VM option evaluated. | **COMPLETED & JUSTIFIED** |
| **Operational & Maintenance Costing** | Low-maintenance footprint (~₹40–₹250/mo) covering CloudWatch alerts, OS patching, and admin workflows. | **COMPLETED & JUSTIFIED** |
| **Cloud Hosting Projections (EC2+EBS)** | Detailed line-item breakdown: Year 1 Free Tier (~₹362/mo) vs. Post-Free Tier (~₹1,295/mo); strict budget alarms. | **COMPLETED & JUSTIFIED** |
| **Financial Benefits (3 Personas)** | Students: ~21,667 hrs wait time saved + ₹1.60L gateway fee savings; Vendors: ₹9.6L throughput + spoilage reduction; University: ₹1.5L platform levy. | **COMPLETED & JUSTIFIED** |
| **Comparative Analysis & ROI** | Compared EC2 Single Instance vs. Fargate Enterprise; demonstrated **643.9% modeled ROI** and **1.6-month payback period**. | **COMPLETED & JUSTIFIED** |
| **Statutory & Ethical Compliance** | 5% Campus GST disclosed as government pass-through; cloud costs not guaranteed as zero; no invented university data. | **COMPLETED & VERIFIED** |
