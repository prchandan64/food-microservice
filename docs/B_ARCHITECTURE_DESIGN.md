# Software Architecture & Design (SAD) — Food Microservice Architecture Specification

## 1. Architectural Philosophy & Bounded Contexts

The **Student Mobility & Lifestyle Platform** employs a distributed Microservices Architecture designed around Domain-Driven Design (DDD) principles. The platform is partitioned into four independent bounded contexts:

```
+-----------------------------------------------------------------------------------+
|                        CAMPUS REVERSE PROXY / INGRESS                             |
|                        (Nginx / Vite Dev Server)                                  |
+-----------------------------------------------------------------------------------+
        |                                       |
        v                                       v
+-------------------------------+       +-------------------------------+
|    TRANSPORTATION SERVICE     |       |         FOOD SERVICE          |
|    (Port 8000 / FastAPI)      |       |     (Port 8001 / FastAPI)     |
|   - Bus lines & GPS tracking  |       |   - Restaurants & Menus       |
|   - Driver dispatch           |       |   - Carts & Orders (Pickup)   |
|   - Token issuance (HS256)    |       |   - Pickup Verification       |
+-------------------------------+       +-------------------------------+
        |                                       |
        v                                       v
+-------------------------------+       +-------------------------------+
|  Transportation PostgreSQL    |       |        Food PostgreSQL        |
|  (Port 5432 / DB: transit_db) |       |  (Port 5433 / DB: food_db)    |
+-------------------------------+       +-------------------------------+
```

### Strict Service Boundaries
- **Food Owns**: Restaurant profiles, operating hours, vendor memberships, menu categories, menu items, student carts, food orders, order status logs, restaurant reviews, and transit stop associations.
- **Foreign Microservices (Transportation, Accommodation, Courier)**: Food never imports foreign Python packages, never connects to Transportation's database (`transit_db`), and never mutates foreign domain tables.
- **Data Autonomy**: Food operates its own persistent PostgreSQL instance (`food-postgres` on port `5433`), with isolated Alembic migration versioning.

---

## 2. Layered Backend Architecture

The Food microservice backend (`services/food/`) is structured following clean layered architecture:

```
services/food/
├── app/
│   ├── api/v1/endpoints/   # Controller Layer: HTTP routing, request parsing, status codes
│   │   ├── auth.py         # Dedicated Food Microservice Authentication & Persona Switching
│   │   ├── restaurants.py  # Restaurant catalog, search, sorting, and category filters
│   │   ├── cart.py         # Single-restaurant persistent cart CRUD
│   │   ├── orders.py       # Checkout, order tracking, and review submission
│   │   ├── vendor.py       # Kitchen queue, status updates, 6-digit verification
│   │   ├── admin.py        # Regulatory approvals and revenue monitoring
│   │   ├── recommendations.py # Explainable autonomous recommendation engine
│   │   ├── integration.py  # Stop-to-restaurant lookup & graceful failure isolation
│   │   └── router.py
│   ├── core/               # Cross-Cutting: App configuration, security, JWT validation, hashing
│   │   ├── config.py
│   │   └── security.py     # HS256 JWT encoding/decoding, RBAC, pickup code hashing
│   ├── db/                 # Data Layer: Engine, session management, seed data
│   │   ├── session.py
│   │   └── seed.py         # 12 Vidyashilp establishments + ~250 items + demo orders
│   ├── models/             # Persistence Layer: SQLAlchemy declarative ORM models
│   │   ├── restaurant.py
│   │   ├── menu.py
│   │   ├── cart.py
│   │   ├── order.py
│   │   ├── review.py
│   │   └── base.py
│   ├── schemas/            # DTO / Contract Layer: Pydantic v2 validation models
│   │   ├── restaurant.py
│   │   ├── menu.py
│   │   ├── cart.py
│   │   ├── order.py
│   │   ├── review.py
│   │   ├── application.py
│   │   └── recommendation.py
│   ├── services/           # Application Business Logic Layer
│   │   ├── restaurant_service.py
│   │   ├── cart_service.py
│   │   ├── order_service.py
│   │   ├── vendor_service.py
│   │   ├── admin_service.py
│   │   └── recommendation_service.py
│   ├── integrations/       # Outbound Anti-Corruption Layer
│   │   └── transportation_client.py
│   └── main.py             # ASGI Bootstrap: Lifespan management, CORS, routing
├── alembic/                # Relational Schema Evolution & Migrations
│   ├── env.py
│   └── versions/
│       ├── 001_initial_food_schema.py
│       └── 002_vidyashilp_campus_locations.py
├── tests/                  # Automated Test Suite (17 Tests: Unit, Integration, Security)
├── Dockerfile              # Multi-stage containerization
└── requirements.txt        # Pinned dependencies
```

---

## 3. Frontend Architecture & Independent Visual Layout

The Food microservice features a completely decoupled frontend architecture that replaces shared transit shells with a tailored, culinary-branded user interface:

### 3.1 Layout Isolation (`FoodLayout`)
All routes prefixed with `/food/*` are encapsulated in `<FoodLayout>`, which provides:
- **`FoodHeader`**: Independent banner displaying **Vidyashilp Campus Food Portal**, campus location subtitle (*Founding Campus, Bettenahalli, Bengaluru – 562110*), live shopping cart badge, active persona badge, and modal sign-in button. Transit alerts and vehicle fleet headers are completely eliminated.
- **`FoodSidebar`**: Dedicated Food navigation drawer containing links only to Food capabilities:
  - *Browse Campus Dining* (`/food`)
  - *Interactive Campus Map* (`/food/map`)
  - *Student Orders & OTP* (`/food/orders`)
  - *Verified Reviews* (`/food/reviews`)
  - *Transit Meal Planner* (`/food/pickup`)
  - *AI Meal Recommender* (`/food/recommendations`)
  - *Kitchen Operations Queue* (`/food/vendor`)
  - *Campus Food Administration* (`/food/admin`)
- **`FoodAuthContext` & `FoodAuthModal`**: Independent session management with token persistence in `food_auth_token` and seamless 1-click persona logins (`student_alex`, `student_maya`, `vendor_chef`, `admin_sarah`).

### 3.2 Geographic Grounding & Interactive Map (`FoodMapPage`)
- Map engine built using **Leaflet** with standard OpenStreetMap tiles, zero external API key requirements.
- Centered at Vidyashilp University Founding Campus: `13.2064° N, 77.5855° E`.
- Distinct marker pins for Campus Core (`🏛️`), Inside Campus dining (`🍽️` Amber), and Outside Campus nearby establishments (`🏫` Slate).
- Interactive popup cards displaying establishment name, cuisine, distance in km, price range, and a direct button to view the menu.

### Layer Responsibilities & Data Flow
1. **API Endpoints (`app/api/`)**: Accept HTTP payloads, perform initial Pydantic schema validation, extract authenticated user claims via FastAPI dependency injection, and delegate to domain services. No direct database queries or raw SQL logic are permitted in endpoint handlers.
2. **Business Services (`app/services/`)**: Implement business rules, enforce the single-restaurant cart invariant, execute atomic price snapshotting, govern the order state machine, compute exact Decimal totals, and handle pickup verification.
3. **Data Models (`app/models/`)**: Define normalized PostgreSQL relations with foreign key cascades, unique constraints, and check constraints.
4. **Schemas (`app/schemas/`)**: Guarantee strict input sanitization and output serialization.

---

## 3. Database Ownership & Relational Design

The Food service operates its own dedicated PostgreSQL database named `food_db`. The schema comprises 13 normalized tables:

1. `restaurants`: Core vendor profiles, campus building locations, contact info, ratings.
2. `restaurant_operating_hours`: Weekly schedules (0=Monday to 6=Sunday) with open/close times and closed flags.
3. `vendor_memberships`: Links platform user IDs (`user_id`) to assigned restaurants with vendor roles (`OWNER`, `MANAGER`, `STAFF`).
4. `restaurant_applications`: Vendor onboarding submissions with application review status (`PENDING`, `APPROVED`, `REJECTED`).
5. `restaurant_bus_stop_associations`: Mapping between campus transit stops and dining halls with walking times.
6. `menu_categories`: Hierarchical category organization per kitchen with ordering ranks.
7. `menu_items`: Food items with decimal price, dietary tags (`VEG`, `NON_VEG`, `VEGAN`), preparation estimates, and inventory levels.
8. `carts`: One-to-one persistent student carts enforcing single-restaurant constraints.
9. `cart_items`: Line items in carts referencing specific menu items and special instructions.
10. `food_orders`: Real orders with snapshot totals, state, payment method (`PAY_ON_PICKUP`), and pickup verification token hashes.
11. `food_order_items`: Price-frozen order snapshots preserving historical purchase costs.
12. `order_status_history`: Audit trail tracking every state transition with timestamps and actor identities.
13. `restaurant_reviews`: Verified reviews restricted to students who have completed an order at that specific kitchen.

---

## 4. Authentication, Token Compatibility & Multi-Tenancy

### Shared Token Verification Strategy
Transportation issues HS256 JWT tokens containing `user_id`, `role`, and `aud="transportation-service"`. Rather than weakening security or disabling audience validation, Food implements a **Multi-Audience Cryptographic Verification Strategy**:
- Supported Audiences: `["transportation-service", "food-service", "campus-platform"]`.
- Secret Key Alignment: Reuses the platform's HS256 shared secret key.
- Rigorous Validation: Enforces digital signature verification, expiration checks (`exp`), and active user token validation.
- Development Bypass: Dedicated dev identity headers (`X-Dev-User-Id`, `X-Dev-Role`) enabled strictly in development environments to support offline multi-persona testing without hardcoded production backdoors.

### Role-Based Access Control (RBAC)
- **STUDENT**: May search menus, manage their own cart, place orders, cancel their own placed orders, view their 6-digit pickup code, and review completed meals.
- **VENDOR**: May view incoming kitchen orders, advance preparation stages, update menu inventory, and submit pickup codes to complete handoffs. Tenancy isolation ensures vendors can access only their assigned restaurant.
- **ADMIN**: May inspect campus-wide dining volume, approve or reject stall onboarding applications, and toggle restaurant visibility.

---

## 5. Inter-Service Communication & Failure Isolation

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
|                    | - Return Fallback Campus Hub Stops
|                    | - Set integration_status: "UNAVAILABLE"
|                    | - Return 200 OK with degraded banner
+--------------------+
```

### Resilience Guarantees
1. **Short Circuit / Timeout**: Outbound HTTP requests use a strict 3.5-second timeout via `httpx`.
2. **Non-Blocking Operation**: The failure of Transportation has zero impact on core Food operations (restaurant discovery, cart operations, checkout, and order status transitions continue unimpeded).
3. **Graceful Fallback**: Returns cached landmark stops (`Central Library Stop`, `Student Center Hub`, `East Campus Dorms`) so students can still estimate walking distances even during transport system maintenance.

---

## 6. Concurrency, Idempotency & Financial Integrity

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
3. If an identical idempotency key is submitted within the idempotency window, the server returns the existing order record without duplicate financial or inventory mutations.
