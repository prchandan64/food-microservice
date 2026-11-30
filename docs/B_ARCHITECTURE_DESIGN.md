# Software Architecture & Design (SAD) — Food Microservice Architecture Specification

## 1. Architectural Philosophy & Bounded Contexts

The **Student Mobility & Lifestyle Platform** at Vidyashilp University employs a distributed Microservices Architecture organized around Domain-Driven Design (DDD) principles. The university digital campus is partitioned into four independent bounded contexts:

```
+---------------------------------------------------------------------------------------------------+
|                                  CAMPUS INGRESS & REVERSE PROXY                                   |
|   - Standalone Production: Caddy Gateway (Port 80/443, Automated TLS, Rate Limiting)              |
|   - Group Multi-Service Composition: Nginx Reverse Proxy (Port 80)                                |
|   - Local Frontend Development: Vite Dev Server Proxy (Port 5173 -> 8001)                         |
+---------------------------------------------------------------------------------------------------+
                               |                                   |
                     (Route: /api/v1/food/*)            (Route: /api/v1/transport/*)
                               |                                   |
                               v                                   v
             +-----------------------------------+   +-----------------------------------+
             |       FOOD MICROSERVICE           |   |     TRANSPORTATION SERVICE        |
             |     (Port 8001 / FastAPI)         |   |       (Port 8000 / FastAPI)       |
             | - Catalog, Menus & Diet Filters   |   | - Bus Routes & Live GPS Tracking  |
             | - Single-Kitchen Cart & Checkout  |   | - Driver Dispatch & Vehicle Fleet |
             | - HMAC-SHA256 Counter Pickup Pass |   | - Campus Token Issuer             |
             | - TransportationClient (1.5s TO)  | <--- (Async REST) --+
             +-----------------------------------+      [1.5s Graceful Fallback]
                               |
                               v
             +-----------------------------------+
             |       FOOD POSTGRESQL DB          |
             |     (food_db / Port 5432)         |
             | - 13 Dedicated Relational Tables  |
             | - Isolated Alembic Migrations     |
             | - Host Port 5433 (Group Compose)  |
             +-----------------------------------+
```

### 1.1 Strict Service Boundaries & Shared-Nothing Storage
- **Food Owns:** Restaurant profiles, operating hours, vendor memberships, menu categories, menu items, student carts, food orders, order status logs, restaurant reviews, and transit stop proximity associations.
- **Foreign Microservices (Transportation, Accommodation, Courier):** Food never imports foreign Python packages, never connects to Transportation's database (`transit_db`), and never mutates foreign domain tables.
- **Data Autonomy:** Food operates its own persistent PostgreSQL instance (`food-postgres`). In the standalone production container network, it communicates on standard port `5432` (`food-postgres:5432`). In the group multi-service development compose file, the host port mapping is exposed as `5433:5432` to eliminate port collisions with Transportation's host port `5432`.
- **Independent Schema Evolution:** Database schema migrations are version-controlled strictly within `services/food/alembic/` (`001_initial_food_schema.py`, `002_vidyashilp_campus_locations.py`), independent of foreign schema changes.

### 1.2 Distribution of Responsibilities Across Group Members
The university platform is divided among group members according to distinct microservice boundaries:
- **Group Member 3 (P R Chandan — Student Author):** Lead System Architect & Engineer for the **Food Microservice**. Responsible for end-to-end Food backend architecture, database modeling, single-kitchen cart logic, transaction idempotency, HMAC-SHA256 pickup verification, Vidyashilp establishment seeding, decoupled React frontend UI/UX, automated testing, and SAD evaluation documentation.
- **Teammate (Group Member 1):** Transportation Microservice (`services/transportation`) — Bus routes, stops, and vehicle tracking.
- **Teammate (Group Member 2):** Accommodation Microservice (`services/accommodation`) — Student hostel listings and room bookings.
- **Teammate (Group Member 4):** Courier Microservice (`services/courier`) — Campus parcel deliveries and handoffs.

---

## 2. Architectural Justification: Microservices vs. Monolithic Architecture

The selection of a microservices architecture was evaluated against a traditional monolithic approach. For our university platform, microservices provided decisive advantages across academic collaboration, operational resilience, and domain separation:

| Evaluation Criterion | Monolithic Architecture (Single Unified App) | Microservices Architecture (Selected Architecture) | Architectural Justification & Impact |
| :--- | :--- | :--- | :--- |
| **Team Autonomy & Academic Division of Labor** | All 4 group members commit to a single codebase. Frequent merge conflicts in routes, ORM models, and dependencies. A single broken commit halts all teammates. | Each microservice is maintained in an autonomous folder with its own `Dockerfile`, `requirements.txt`, test suite, and database. | **Decisive Advantage:** Group Member 3 engineered, tested, and published the Food microservice without dependency bottlenecks or risk to teammates' deliverables. |
| **Fault Isolation & Blast Radius** | A memory leak, uncaught exception, or infinite loop in GPS vehicle tracking or parcel dispatch crashes the entire process, taking campus dining offline. | Fault boundaries are physical container boundaries. If the Transportation service crashes, the Food microservice continues operating with 100% availability. | **Decisive Advantage:** High-stakes lunch-rush food ordering cannot be disrupted by bugs in transit tracking or hostel bookings. |
| **Data Sovereignty & Schema Independence** | Single shared database. Schema alterations require whole-team coordination, risk table locking, and create tight cross-domain coupling. | Shared-nothing persistence. Food operates `food_db` independently. Foreign entities (e.g. transit stops) are referenced solely by plain UUID strings. | **Decisive Advantage:** Food added 12 campus establishments, 24 categories, and 93 dishes without altering or locking `transit_db`. |
| **Technology Stack Flexibility** | The entire team must agree on a single language, web framework, and ORM version across all domains. | Each service can adopt specialized tooling. Food selected FastAPI with Pydantic v2 and SQLAlchemy 2.0 for high async throughput and strict Decimal financial math. | **High Benefit:** Allowed domain-specific optimization without imposing constraints on other student modules. |
| **Independent Deployability** | Every minor menu update or bug fix requires redeploying the entire campus platform binary. | Food deploys independently via its own container image and CI workflow (`.github/workflows/ci.yml`). | **High Benefit:** Zero-downtime updates to cafeteria menus without restarting other campus services. |
| **Operational & Infrastructure Complexity** | Simpler local execution (single command, single database). | Requires container orchestration (Docker Compose) to manage multiple services, networks, and environment variables. | **Managed Tradeoff:** Docker Compose scripts (`docker-compose.yml`, `docker-compose.food.prod.yml`) fully automate multi-container orchestration. |

---

## 3. Cost Comparison: Monolithic vs. Microservices Architecture (Fair & Equivalent Scope)

To ensure a rigorous, scientifically valid cost comparison, we contrast hosting the **Food Microservice** application scope under two deployment models using **identical workload assumptions**:
- **Workload Scope:** Vidyashilp University dining operations (12 campus establishments, 24 menu categories, 93 menu items, student cart, order processing, pickup verification, reviews, and transit proximity lookup).
- **Target Audience:** ~2,500 active campus users; **500 pre-ordered meals per academic day** during peak lunch periods.
- **Hardware Target:** Single host / virtual server deployment on standard commercial cloud compute (AWS EC2 / EBS).

| Cost & Resource Dimension | Monolithic Architecture (Single Heavy Unified Process) | Containerized Microservices Architecture (FastAPI + React + Caddy Stack) | Comparative Analysis & Rationale |
| :--- | :--- | :--- | :--- |
| **Runtime Memory Footprint** | Monolithic runtimes (e.g., standard Django/Rails/Spring with monolithic dependencies, asset pipelines, and shared background workers) typically consume **1.2 GB – 2.0 GB RAM** baseline at idle/moderate load. | Modular lightweight stack: FastAPI Backend (< 90 MB) + PostgreSQL 16 (< 60 MB) + Caddy Gateway (< 35 MB) + React Static (< 10 MB). **Total Stack RAM: ~280 MB**. | **Microservices achieve a 4× to 7× reduction in memory consumption** for the Food service domain due to lightweight async ASGI components. |
| **Minimum Cloud Compute Instance** | Requires at least an AWS **`t3.small`** (2 vCPU, 2 GB RAM) or **`t3.medium`** (2 vCPU, 4 GB RAM) to prevent Out-Of-Memory (OOM) swapping during peak hours. | Comfortably operates on an AWS **`t3.micro`** (2 vCPU, 1 GB RAM) with > 65% memory headroom available for OS buffers and caching. | Microservices architecture allows running on a smaller compute tier for this workload. |
| **Estimated Commercial Compute Cost (Monthly)** | AWS `t3.small` Linux On-Demand: ~$15.18/mo + 20 GB gp3 ($1.60) + 18% GST ($3.02) = **$19.80 / mo (~₹1,663 / month)**. | AWS `t3.micro` Linux On-Demand: ~$7.60/mo + 15 GB gp3 ($1.20) + 18% GST ($1.58) = **$10.38 / mo (~₹872 / month)**. | **Microservices reduce raw cloud compute expenditure by ~47% (~₹791/month or ~₹9,500/year)** for equivalent Food service workload. |
| **Free-Tier Compatibility (Year 1)** | Ineligible for standard Free Tier compute allowance (which is restricted to `t2.micro` / `t3.micro` 750 hrs/mo). Incurs immediate compute charges from Day 1. | Fully eligible for the AWS 12-Month Free Tier compute allocation (750 hrs/mo of `t3.micro`), incurring only minimal EBS and snapshot storage fees (~₹362/month). | Allows low-risk university deployment during the initial academic trial year. |
| **Downtime & Blast Radius Cost** | If a background worker or memory leak halts the monolithic process, 100% of cafeteria pre-orders fail during the 45-minute lunch rush, causing queue chaos and lost vendor revenue. | Food microservice runs isolated in Docker; auto-restarts (`restart: unless-stopped`) in $< 5\text{ s}$ without affecting or being affected by other services. | Significantly lowers financial and operational downtime risk during peak campus hours. |
| **Maintenance & Engineering Effort** | High code merge conflict overhead; complex regression testing across unrelated platform features on every minor release. | Focused, independent repository structure; automated CI suite (17 tests) runs in **6.90 seconds**, enabling rapid bug fixes. | Saves developer hours and administrative maintenance overhead. |

*Note: Cost figures represent modeled standard AWS on-demand pricing in Mumbai (`ap-south-1`) with statutory 18% Indian GST. AWS Free Tier benefits are subject to account eligibility and expire after 12 months, after which commercial standard rates apply.*

---

## 4. Technology Selection & Justification Matrix

Every technology chosen for the Food microservice was evaluated against viable alternatives to balance performance, reliability, and academic development constraints:

| Tier / Role | Selected Technology | Evaluated Alternatives | Technical Justification & Tradeoff Analysis |
| :--- | :--- | :--- | :--- |
| **Backend Framework** | **FastAPI (Python 3.11)** | Django, Flask, Express.js (Node.js) | Native asynchronous ASGI concurrency; automatic OpenAPI 3.0 documentation; automatic request validation via Pydantic v2; sub-6ms response times with $< 90\text{ MB}$ memory footprint. Django was rejected as unnecessarily heavyweight for a focused microservice; Flask was rejected due to lack of native async and schema validation. |
| **Primary Database** | **PostgreSQL 16** | MongoDB, MySQL, SQLite | Relational ACID transaction compliance; native `NUMERIC(10,2)` for exact financial arithmetic; robust B-tree indexing for sub-millisecond menu lookups; row-level locking (`SELECT ... FOR UPDATE`) for inventory decrement integrity. MongoDB was rejected due to lack of enforced schema constraints and multi-document ACID transaction overhead. |
| **ORM & Migrations** | **SQLAlchemy 2.0 + Alembic** | Tortoise ORM, Raw SQL | Industry-standard 2.0 declarative typing; parameterized SQL injection prevention; reliable database schema versioning across dev and CI. Raw SQL was rejected to prevent injection vulnerabilities and schema drift across team members. |
| **Frontend Framework** | **React 19 + TypeScript + Vite** | Next.js, Vue.js, Angular | Fast client-side rendering (SPA); strict compile-time type safety; sub-second Vite Hot Module Replacement (HMR); highly optimized production bundle (755 kB JS raw, ~186 kB gzip). Next.js SSR was rejected as it adds server-side Node.js hosting complexity without benefit for an authenticated campus portal. |
| **UI Styling & Design** | **Tailwind CSS + Lucide Icons** | Bootstrap, Material UI (MUI) | Utility-first CSS eliminates bloated style sheets; complete responsive control across mobile and desktop; accessible culinary branding with zero runtime CSS-in-JS overhead. |
| **Mapping Engine** | **Leaflet + OpenStreetMap** | Google Maps Platform, Mapbox | **100% open-source with zero API key requirements or billing quotas**. Provides interactive marker pins, distance tags, and popups centered at Vidyashilp University (`13.2064° N, 77.5855° E`) without financial risk. |
| **Ingress & Gateway** | **Caddy Server 2** | Nginx, Traefik, AWS ALB | Automated Let's Encrypt SSL/TLS provisioning; clean reverse proxy syntax; integrated HTTP/2 and gzip compression; ultra-low memory footprint ($< 35\text{ MB}$ RAM). Used as the production gateway; Nginx is used in group multi-service compose; Vite proxy is used in local frontend development. |
| **Packaging & Orchestration** | **Docker + Docker Compose** | Bare-metal PM2 / Systemd, Kubernetes | 12-factor application compliance; identical runtime environments across Windows, Linux, and CI; multi-stage Dockerfile (`python:3.11-slim`) caching dependencies. Kubernetes was rejected as massive architectural overkill for a university microservice. |

---

## 5. Layered Backend Architecture & Modular Design

The Food microservice backend (`services/food/`) is structured following clean three-tier architectural layering with strict separation of concerns:

```
services/food/
├── app/
│   ├── api/v1/endpoints/   # Presentation / Controller Layer: HTTP routing, parameter extraction
│   │   ├── auth.py         # Dedicated Food Microservice Auth & 1-Click Persona Switcher
│   │   ├── restaurants.py  # Restaurant directory, search, cuisine filters, and detail views
│   │   ├── cart.py         # Single-restaurant persistent cart CRUD
│   │   ├── orders.py       # Transactional checkout, order history, and review submissions
│   │   ├── vendor.py       # Live Kitchen queue, status progression, 6-digit pickup verification
│   │   ├── admin.py        # Stall onboarding approvals and platform analytics
│   │   ├── recommendations.py # Explainable Multi-Criteria Recommendation Engine
│   │   ├── integration.py  # Stop-to-restaurant lookup & failure isolation
│   │   └── router.py       # Master API router aggregating v1 endpoints
│   ├── core/               # Cross-Cutting Concerns: Configuration, security, JWT, hashing
│   │   ├── config.py       # Pydantic BaseSettings loading from environment variables
│   │   └── security.py     # HS256 JWT validation, multi-audience checking, HMAC pickup hashing
│   ├── db/                 # Data Access Layer: Engine, connection pool, seed data
│   │   ├── session.py      # SQLAlchemy QueuePool session factory (pool_size=5, max_overflow=10)
│   │   └── seed.py         # Vidyashilp seed data: 12 establishments + 24 categories + 93 items + demo orders
│   ├── models/             # Persistence Layer: SQLAlchemy declarative ORM entities
│   │   ├── restaurant.py   # Restaurant, OperatingHours, VendorMembership, Application, BusAssociation
│   │   ├── menu.py         # MenuCategory, MenuItem
│   │   ├── cart.py         # Cart, CartItem
│   │   ├── order.py        # FoodOrder, FoodOrderItem, OrderStatusHistory
│   │   ├── review.py       # RestaurantReview
│   │   └── base.py         # Declarative Base
│   ├── schemas/            # Data Transfer Objects (DTO) / Contract Layer: Pydantic v2 schemas
│   │   ├── restaurant.py, menu.py, cart.py, order.py, review.py, application.py, recommendation.py
│   │   └── auth.py, health.py
│   ├── services/           # Domain Business Logic Layer
│   │   ├── restaurant_service.py   # Catalog filtering, distance calculations, search
│   │   ├── cart_service.py         # Single-restaurant conflict rules, Decimal math
│   │   ├── order_service.py        # Atomic checkout, inventory decrements, pickup PIN generation
│   │   ├── vendor_service.py       # Kitchen status progression, PIN verification
│   │   ├── admin_service.py        # Stall application workflow, metrics aggregation
│   │   └── recommendation_service.py # Multi-criteria heuristic scoring
│   ├── integrations/       # Outbound Anti-Corruption Layer (ACL)
│   │   └── transportation_client.py # Async HTTP client with strict 1.5s timeout & fallback
│   └── main.py             # ASGI Bootstrap: Lifespan management, CORS, routing
├── alembic/                # Relational Schema Evolution & Migrations
│   ├── env.py
│   └── versions/
│       ├── 001_initial_food_schema.py
│       └── 002_vidyashilp_campus_locations.py
├── tests/                  # Automated Test Suite (17 Tests: Unit, Integration, Security)
├── Dockerfile              # Multi-stage containerization (python:3.11-slim)
└── requirements.txt        # Pinned production dependencies
```

### Separation of Concerns
1. **Presentation / Routing Layer (`app/api/`)**: Validates input syntax via Pydantic schemas, extracts authenticated user context via FastAPI dependencies, and delegates directly to domain services. No direct database queries or raw SQL logic are permitted in endpoints.
2. **Business Logic Layer (`app/services/`)**: Enforces core domain invariants (single-kitchen cart constraint, inventory decrement rules, price snapshotting, HMAC pickup verification, and order state transitions).
3. **Persistence Layer (`app/models/`)**: Defines relational schemas with foreign key cascades, unique constraints, and B-tree indexes.
4. **Outbound Integration Layer (`app/integrations/`)**: Encapsulates external inter-service communication behind an Anti-Corruption Layer with strict timeout and fallback handling.

---

## 6. Frontend Architecture & Independent Visual Layout

The Food microservice features a decoupled frontend application (`frontend/src/`) that replaces shared transit layouts with a tailored, culinary-branded interface:

### 6.1 Layout Isolation (`FoodLayout`)
All routes prefixed with `/food/*` are encapsulated in `<FoodLayout>`, providing:
- **`FoodHeader`**: Independent banner displaying **Campus Food Portal | Vidyashilp University**, campus location subtitle (*Founding Campus, Bettenahalli, Bengaluru – 562110*), live cart badge, active persona indicator, and modal sign-in button. Transit alerts and vehicle fleet headers are completely eliminated.
- **`FoodSidebar`**: Dedicated Food navigation drawer containing links only to Food capabilities:
  - *Browse Campus Dining* (`/food`)
  - *Interactive Campus Map* (`/food/map`)
  - *Student Orders & Pass* (`/food/orders`)
  - *Verified Reviews* (`/food/reviews`)
  - *Transit Meal Planner* (`/food/pickup`)
  - *AI Recommendations* (`/food/recommendations`)
  - *Kitchen Operations Queue* (`/food/vendor`)
  - *Campus Food Administration* (`/food/admin`)
- **`FoodAuthContext` & `FoodAuthModal`**: Independent session management with token persistence in `food_auth_token` and 1-click persona switching (`student_alex`, `student_maya`, `vendor_chef`, `admin_sarah`).

### 6.2 Geographic Grounding & Interactive Map (`FoodMapPage`)
- Map engine built using **Leaflet** with standard OpenStreetMap tiles, zero external API key requirements.
- Centered at Vidyashilp University Founding Campus: `13.2064° N, 77.5855° E`.
- Distinct marker pins for Campus Core (`🏛️`), Inside Campus dining (`🍽️` Amber), and Outside Campus nearby establishments (`🏫` Slate).
- Interactive popup cards displaying establishment name, cuisine, distance in km, price range, and a direct button to view the menu.

---

## 7. Database Ownership & Relational Design

The Food microservice operates its own dedicated PostgreSQL 16 database named `food_db` (hosted in the `food-prod-postgres` container). The schema comprises **13 normalized application domain tables plus 1 Alembic schema tracking table (`alembic_version`), totaling 14 tables in PostgreSQL 16**:

### 7.1 Verified Table Inventory & Live Record Counts

| # | Table Name | Type | Live Record Count | Primary Responsibility & Domain Role |
|---|---|---|---|---|
| 1 | `restaurants` | Domain Entity | **12** | Core establishment profiles, campus locations, cuisines, rating averages, active states. |
| 2 | `restaurant_operating_hours` | Dependent Table | **84** | Weekly operating schedule (7 days × 12 establishments = 84 rows) with open/close times and closed flags. |
| 3 | `vendor_memberships` | Association Table | **2** | Role-based assignment of vendor users (`vendor_chef`) to specific dining stalls (`OWNER`, `STAFF`). |
| 4 | `restaurant_applications` | Workflow Entity | **0** | Prospective vendor onboarding submissions with licensing info and administrative approval state. |
| 5 | `restaurant_bus_stop_associations`| Association Table | **1** | Proximity mapping between campus transit shuttle terminals and dining halls with walking times. |
| 6 | `menu_categories` | Domain Entity | **24** | Hierarchical menu categorization per kitchen (e.g. Daily Thalis, Bakery, South Indian Tiffins). |
| 7 | `menu_items` | Domain Entity | **93** | Individual food items with exact decimal prices, dietary classifications, inventory, and prep times. |
| 8 | `carts` | Domain Entity | **5** | Persistent shopping carts bound strictly to a single authenticated student and single kitchen. |
| 9 | `cart_items` | Dependent Table | **0** | Active cart line items referencing menu items and special preparation instructions. |
| 10 | `food_orders` | Transactional Entity| **5** | Real orders with immutable totals, state progression, and HMAC-SHA256 pickup verification hashes. |
| 11 | `food_order_items` | Snapshot Entity | **6** | Price-frozen historical line items capturing exact item names and prices at order placement. |
| 12 | `order_status_history` | Audit Log | **18** | Immutable audit trail tracking every order state transition, timestamp, and acting user ID. |
| 13 | `restaurant_reviews` | Social Entity | **1** | Verified student dining ratings (1–5 stars) and comments, strictly restricted to completed orders. |
| 14 | `alembic_version` | Migration Metadata | **1** | Version tracking for relational database schema evolution (`version_num = '002_vidyashilp_locations'`). |

### 7.2 Primary Keys, Foreign Keys & Referential Integrity
- **Primary Keys:** Every table enforces a 36-character UUID primary key (`character(36)`), guaranteeing globally unique IDs without central sequence bottlenecks.
- **Cascade & Deletion Safety Rules:**
  - `food_orders.restaurant_id` $\rightarrow$ `ON DELETE RESTRICT`: Prevents accidental deletion of a restaurant that has active or past orders.
  - `food_order_items.order_id` $\rightarrow$ `ON DELETE CASCADE`: Deleting an order cleans up its child line items.
  - `food_order_items.item_id` $\rightarrow$ `ON DELETE SET NULL`: **Critical Data Integrity Rule**: If a vendor permanently removes a menu item from their catalog, historical receipts remain intact; the order item's `item_name_snapshot` and `unit_price_snapshot` are preserved forever.
  - `cart_items.cart_id` $\rightarrow$ `ON DELETE CASCADE`: Clearing or deleting a cart automatically removes all child items.
  - `order_status_history.order_id` $\rightarrow$ `ON DELETE CASCADE`: Historical audit entries cascade on order cleanup.
  - `restaurant_reviews.order_id` $\rightarrow$ `ON DELETE CASCADE`: Reviews strictly track valid completed order IDs.

### 7.3 Data Types, Constraints & Index Optimization
- **Monetary Precision:** All currency fields (`subtotal_amount`, `tax_amount`, `fee_amount`, `total_amount`, `unit_price_snapshot`, `price`) use PostgreSQL **`numeric(10, 2)`** paired with Python `Decimal` and `ROUND_HALF_UP` banking rounding to eliminate floating-point drift.
- **Unique Constraints:**
  - `ix_carts_user_id`: `UNIQUE, btree (user_id)` $\rightarrow$ Enforces the architectural rule that each student can have only one active cart.
  - `ix_food_orders_order_number`: `UNIQUE, btree (order_number)` $\rightarrow$ Prevents duplicate order numbers.
  - `ix_food_orders_idempotency_key`: `UNIQUE, btree (idempotency_key)` $\rightarrow$ Enforces transaction idempotency on checkout.
  - `ix_restaurant_reviews_order_id`: `UNIQUE, btree (order_id)` $\rightarrow$ Enforces exactly one verified review per completed order.
  - `ix_restaurants_slug`: `UNIQUE, btree (slug)` $\rightarrow$ Guarantees collision-free URL routing.
- **B-Tree Indexes:** Dedicated B-tree indexes optimize query performance on frequently filtered columns (`ix_food_orders_user_id`, `ix_food_orders_restaurant_id`, `ix_food_orders_status`, `ix_food_orders_pickup_code`, `ix_menu_items_restaurant_id`, `ix_menu_items_category_id`, `ix_menu_items_is_available`).

### 7.4 Transaction Management & API-Driven Updates
- **ACID Transaction Boundaries:** All database mutations initiated through application REST APIs are wrapped in explicit SQLAlchemy `SessionLocal` transaction blocks with automatic commit on success and rollback on exceptions.
- **Atomic Concurrency for Inventory:** Inventory decrements during checkout execute conditional SQL updates (`UPDATE menu_items SET inventory_count = inventory_count - :qty WHERE item_id = :id AND inventory_count >= :qty`) within serializable/read-committed transactions.
- **Historical Immutability:** Unit prices and item names are permanently snapshotted in `food_order_items` during checkout, isolating customer receipts from subsequent vendor catalog edits.

### 7.5 Database Persistence via Docker Volumes
- **Persistent Storage:** PostgreSQL 16 data files reside entirely inside the managed Docker named volume **`food-deploy_food_postgres_data`**, mounted at `/var/lib/postgresql/data`.
- **Shutdown & Restart Verification:** Empirical testing confirmed that gracefully stopping all four containers and restarting the stack leaves all 14 tables, 12 restaurants, 24 categories, 93 menu items, 5 orders, and 1 review completely intact and verified.

---

## 8. Authentication, Token Compatibility & Multi-Tenancy

### 8.1 Stateless Token Architecture (No Local Passwords Table)
The Food microservice deliberately **does not store user passwords or maintain a local `users` credentials table** in `food_db`. Instead, user identity is managed through a stateless cryptographic architecture:
- **Stateless Bearer JWTs:** Client identity is asserted via cryptographically signed **HS256 JWT access tokens** validated in `app/core/security.py`.
- **Multi-Audience Validation:** To support seamless campus platform Single Sign-On (SSO) while preventing confused-deputy token replay attacks, Food enforces explicit audience whitelisting:
  $$\text{Supported Audiences} = [\text{"food-service"}, \text{"transportation-service"}, \text{"campus-platform"}]$$
- **Claim Extraction:** User ID (`sub` / `user_id`), email, full name, and role claims (`role`) are extracted directly from the verified token payload.
- **Tenant & Vendor Authorization:** Vendor access to kitchen queues is governed by matching the authenticated `user_id` against the `vendor_memberships` table in `food_db`, ensuring vendors can access only their assigned restaurant.

### 8.2 Role-Based Access Control (RBAC)
- **STUDENT**: May search menus, manage their own cart, place orders, cancel their own placed orders, view their 6-digit pickup code, and review completed meals.
- **VENDOR**: May view incoming kitchen orders, advance preparation stages, update menu inventory, and submit pickup codes to complete handoffs. Tenancy isolation ensures vendors can access only their assigned restaurant.
- **ADMIN**: May inspect campus-wide dining volume, approve or reject stall onboarding applications, and toggle restaurant visibility.

---

## 9. Inter-Service Communication & Failure Isolation

To facilitate dining pickup planning around campus shuttle schedules, Food interfaces with Transportation via an Anti-Corruption Integration Layer (`TransportationClient`):

```
+--------------------+            GET /api/v1/transport/stops            +----------------------+
|    Food Service    | -------------------------------------------------> |Transportation Service|
| (Port 8001)        |                                                    | (Port 8000)          |
|                    | <------------------------------------------------- |                      |
|                    |               HTTP 200 OK (Stops List)             +----------------------+
|                    |
|                    |            Connection Timeout / 5xx Error          +----------------------+
|                    | ----------------- X (Offline) ------------------>  |Transportation Service|
|                    |                                                    | (Port 8000 - DOWN)   |
|                    | [Graceful Degradation]                             +----------------------+
|                    | - Return Fallback Campus Hub Stops (3 Stops)
|                    | - Return 200 OK with informational banner
+--------------------+
```

### Resilience Guarantees
1. **Short Circuit / Timeout:** Outbound HTTP requests enforce a strict **1.5-second timeout** via `httpx.AsyncClient(timeout=1.5)`.
2. **Non-Blocking Operation:** The failure or absence of Transportation has zero impact on core Food operations (restaurant discovery, cart operations, checkout, and order status transitions continue unimpeded).
3. **Graceful Fallback:** Returns cached landmark stops (`Vidyashilp Campus Main Gate Shuttle Stop`, `North Academic Pavilion Bus Bay`, `Central Dining Commons Transit Point`) so students can still estimate walking distances even during transport system maintenance.

---

## 10. Concurrency, Idempotency & Financial Integrity

### Monetary Calculations
All monetary representations use Python `Decimal` and PostgreSQL `NUMERIC(10, 2)`. Line item subtotals, a 5% campus dining tax, and a ₹5.00 packaging fee are computed using explicit half-up rounding (`ROUND_HALF_UP`):
$$\text{Tax} = \text{round}_{0.01}(\text{Subtotal} \times 0.05)$$
$$\text{Total} = \text{Subtotal} + \text{Tax} + \text{Fee}$$

### Transactional Order Placement & Idempotency
1. Client generates an idempotency key (UUID string) per checkout attempt.
2. In an atomic database transaction:
   - Verify cart existence and retrieve line items.
   - Re-validate that all items belong to an active restaurant.
   - Atomically decrement `inventory_count` for items with finite stock (`UPDATE menu_items SET inventory_count = inventory_count - :qty WHERE item_id = :id AND inventory_count >= :qty`).
   - Create `food_orders` and `food_order_items` recording exact price snapshots.
   - Generate and hash the 6-digit pickup verification token.
   - Clear the student's cart.
   - Commit transaction.
3. If an identical idempotency key is submitted within the idempotency window, the server returns the existing order record without duplicate financial or inventory mutations (`ix_food_orders_idempotency_key`).
