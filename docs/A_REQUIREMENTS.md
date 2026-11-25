# Software Architecture & Design (SAD) — Food Microservice Requirements Specification

## 1. Executive Summary & Problem Statement

In modern university environments, dining infrastructure is often characterized by peak lunch/dinner congestion, disjointed food vendors, paper-based queue slips, and high coordination costs between academic lecture timetables and meal collection. Furthermore, students commuting via campus transit frequently waste time waiting in cafeteria queues between transit arrivals and scheduled classes.

The **Food Microservice** within the **Student Mobility & Lifestyle Platform** at **Vidyashilp University, Bengaluru** provides an autonomous, microservice-based digital dining ecosystem. Operating alongside Transportation, Accommodation, and Courier microservices, Food empowers students and campus staff to:
1. Discover campus kitchens across the **Vidyashilp University Founding Campus** (#125, Bettenahalli, Kundana Hobli, Chapparkallu Road, Bengaluru – 562110; Lat 13.2064° N, Lng 77.5855° E) and surrounding student hubs (Rajanukunte, Kundana, Bettenahalli).
2. Filter establishments by location category (**Inside Campus** vs. **Outside Campus**), inspect exact walking/driving distance in kilometers, browse categorized menus with authentic Karnataka and multi-cuisine offerings, verify dietary flags (`VEG`, `NON_VEG`, `JAIN`, `HALAL`), and check spice levels.
3. Explore establishments on an interactive **OpenStreetMap (Leaflet)** campus map with custom pins, distance tags, and popup directory cards.
4. Maintain persistent shopping carts strictly restricted to a single kitchen per checkout to guarantee operational integrity.
5. Place orders using a non-fraudulent, zero-financial-risk **Pay on Pickup** counter-payment baseline with real-time state tracking (`PLACED -> ACCEPTED -> PREPARING -> READY -> COMPLETED / CANCELLED`).
6. Securely authenticate counter pickup via an HMAC-SHA256 verified 6-digit numeric token generated per order.
7. Coordinate meal pickups with campus shuttle schedules via stop-to-restaurant proximity mapping with resilient failure isolation.
8. Receive explainable dining recommendations tailored to student budget, prep time, and dietary constraints.

---

## 2. Key Stakeholders & Personas

| Stakeholder Persona | Role in Platform | Core Objectives & Authentication Profile |
| :--- | :--- | :--- |
| **Alex Chen (Student)** | Undergraduate Student | Commuter student needing rapid lunch discovery between lectures, vegetarian and regional meal filtering, affordable pricing (< ₹150), and zero waiting time during 15-minute passing periods. Access via demo persona card (`student_alex`). |
| **Maya Patel (Student)** | Postgraduate Scholar | Resident student exploring healthy bowls, continental cuisine, and nearby evening dinner options around Rajanukunte. Access via demo persona card (`student_maya`). |
| **Chef Rajesh Sharma (Vendor)** | Kitchen Operator & Head Chef | Manages Vidyashilp Central Canteen (Annapoorna Hall) and Shilp Café. Requires live ticket queue screen, one-click order state transitions, real-time menu item stock toggling, and cryptographically secure 6-digit pickup verification to prevent meal theft. Access via (`vendor_chef`). |
| **Sarah Jenkins (Campus Admin)** | University Operations Manager | Reviews dining partner onboarding applications, verifies food hygiene credentials, monitors dining revenue, and toggles stall operational states. Access via (`admin_sarah`). |
| **System Architect (Group Member 3)** | Engineering | Enforces zero coupling to foreign databases, resilient graceful degradation if Transportation is down, strict Decimal precision for monetary calculations, and idempotency across API transactions. |

---

## 3. Business & Functional Requirements (FR)

### FR-1: Restaurant Discovery & Location Directory
- **FR-1.1**: The system shall list all approved and active campus dining stalls and kitchens centered around Vidyashilp University Founding Campus (13.2064° N, 77.5855° E).
- **FR-1.2**: Support dual location categorization: **Inside Campus** (4 establishments: Annapoorna Central Canteen, Shilp Café & Bakery, Dragon Wok, The Green Bowl) and **Outside Campus** (8 establishments: Veerashyva Thatte Idli, Shreeshaila Khanavali, Cart-o-Cafe, Rajanukunte Donne Biriyani, Sri Raghavendra Hotel, Halli Sobagu, Subway, Yablaka).
- **FR-1.3**: Support full-text search across restaurant names, descriptions, cuisines, and menu items.
- **FR-1.4**: Support filtering by cuisine (`South Indian & Thalis`, `North Karnataka Jolada Rotti`, `Café & Continental`, `Asian Street Food`, etc.), dietary type (`VEG`, `NON_VEG`, `JAIN`, `HALAL`), maximum budget, and preparation time.
- **FR-1.5**: Calculate dynamic average star ratings and review counts from verified completed orders.
- **FR-1.6**: Render an interactive OpenStreetMap (Leaflet) view with campus reference pins, establishment markers, distance in km, and popup links.

### FR-2: Menu Management & Catalog
- **FR-2.1**: Each restaurant shall organize menu items under custom active categories (e.g., Breakfast & Tiffins, Daily Student Thalis, Sourdough Sandwiches, Biriyanis).
- **FR-2.2**: Each menu item must define name, price (Decimal INR currency), dietary classification, spice level, preparation time estimate (minutes), inventory count, and availability status.
- **FR-2.3**: Vendors may toggle availability or update remaining inventory in real-time.

### FR-3: Single-Restaurant Shopping Cart
- **FR-3.1**: Each authenticated student maintains exactly one active persistent cart.
- **FR-3.2**: Enforce single-restaurant boundary: adding an item from a different kitchen rejects the request with HTTP 409 Conflict, triggering a user-friendly frontend modal allowing the student to replace the cart or cancel.
- **FR-3.3**: Monetary calculations must compute line-item subtotals, a 5% Campus GST/Tax, and a ₹5.00 eco-friendly packaging fee using exact two-decimal banker's rounding (`ROUND_HALF_UP`). Floating-point arithmetic is strictly forbidden.

### FR-4: Transaction-Safe Checkout & Idempotency
- **FR-4.1**: Checkout creates orders transactionally with payment method set to `PAY_ON_PICKUP`.
- **FR-4.2**: Prevent duplicate submissions using client-supplied idempotency keys (`idempotency_key` string stored on the order entity).
- **FR-4.3**: Atomic price snapshotting: unit price and item names are permanently recorded on `food_order_items` to protect against subsequent vendor menu price revisions.
- **FR-4.4**: Tracked inventory is automatically decremented inside the checkout transaction.

### FR-5: Order Lifecycle & Pickup Verification
- **FR-5.1**: Strictly governed state machine: `PLACED -> ACCEPTED -> PREPARING -> READY -> COMPLETED` (or `CANCELLED` / `REJECTED`).
- **FR-5.2**: Cancellation is permitted only while in `PLACED` state. Cancelling restores decremented inventory.
- **FR-5.3**: Upon order creation, a cryptographic 6-digit numeric pickup pass is generated using HMAC-SHA256 over `(order_id, student_id, secret_salt)` and stored hashed. The plain text code is rendered only on the student's mobile order pass.
- **FR-5.4**: The vendor enters the 6-digit code at pickup; the server computes the HMAC hash and transitions the order to `COMPLETED` upon match.

### FR-6: Multi-Criteria Academic Scoring Engine (MCA-SE) Recommendations
- **FR-6.1**: Provide explainable restaurant recommendations scored between 0 and 100%.
- **FR-6.2**: Factor weights: Dietary Alignment (25%), Budget Affordability (25%), Prep Speed (20%), User Rating (15%), and Student Order History (15%).
- **FR-6.3**: Return human-readable transparency justifications (e.g., *"100% vegetarian menu matching your profile"*, *"Under your ₹150 budget limit"*).

### FR-7: Transit-Dining Proximity Planning & Failure Isolation
- **FR-7.1**: Map campus shuttle stops to dining halls with walking distance estimates (minutes and meters).
- **FR-7.2**: Inter-service communication with Transportation via HTTP REST (`GET /api/v1/transport/stops`).
- **FR-7.3**: Circuit breaker / timeout fallback (3.5s): If the Transportation service is unreachable or returns 5xx, the Food service gracefully degrades by returning fallback transit stops with an explicit warning banner without crashing or blocking dining workflows.

### FR-8: Vendor Operations & Admin Governance
- **FR-8.1**: Prospective food vendors submit stall registration applications containing business details, proposed cuisines, operating hours, and fssai/license info.
- **FR-8.2**: Platform Admins review pending applications with an Approve/Reject workflow that automatically provisions restaurant records and assigns vendor ownership.
- **FR-8.3**: Vendor dashboard provides live kitchen queues, order status advancement, menu CRUD, and daily sales metrics.

---

## 4. Non-Functional Requirements (NFR)

| ID | Quality Attribute | Requirement Specification |
| :--- | :--- | :--- |
| **NFR-1** | **Performance & Latency** | Read endpoints (`GET /restaurants`, `GET /menu`) must respond in < 100ms at p95 under standard load. Cart recalculations must complete in < 25ms. |
| **NFR-2** | **Availability & Resilience** | Food service availability must exceed 99.5%. Complete failure isolation from Transportation, Courier, and Accommodation; an outage in Transportation must not degrade core ordering capabilities. |
| **NFR-3** | **Monetary Integrity** | Strict use of Python `Decimal` and PostgreSQL `NUMERIC(10, 2)`. Zero floating-point rounding anomalies across subtotals, taxes, and fees. |
| **NFR-4** | **Security & RBAC** | All write/order endpoints require cryptographic HS256 JWT validation. Multi-audience verification (`transportation-service`, `food-service`, `campus-platform`). Role-based access control (STUDENT, VENDOR, ADMIN). Cross-user and cross-vendor tenancy isolation enforced at SQL layer. |
| **NFR-5** | **Data Consistency** | ACID transactional guarantees for checkout, stock deduction, and status transitions via SQLAlchemy context managers and PostgreSQL row locks. |
| **NFR-6** | **Maintainability & Modularity** | Clean layered architecture separating controllers (API routes), application services, data access (SQLAlchemy ORM models), and DTO schemas (Pydantic v2). Zero direct imports of foreign microservice code or databases. |

---

## 5. Acceptance Criteria

1. **AC-1 (Catalog)**: Browsing `/api/v1/food/restaurants` returns seeded campus kitchens with correct active hours, cuisine tags, and rating averages.
2. **AC-2 (Cart Enforcement)**: Adding an item from Kitchen B when Kitchen A items exist in the cart returns HTTP 409 Conflict.
3. **AC-3 (Order Creation)**: Checkout locks prices, creates order items with snapshot data, decrements stock, and returns a 6-digit pickup code.
4. **AC-4 (Pickup Verification)**: Entering an invalid pickup code returns HTTP 400; entering the valid code marks order as `COMPLETED`.
5. **AC-5 (Resilient Integration)**: When Transportation is simulated offline, `/api/v1/food/integration/transit-stops` responds with cached/fallback stops and `status: "UNAVAILABLE"` without throwing 500 errors.
6. **AC-6 (Automated Verification)**: All unit, integration, security, and transaction tests pass 100% in local test runs and GitHub Actions CI.
