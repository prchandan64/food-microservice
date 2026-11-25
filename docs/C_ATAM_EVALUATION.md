# Software Architecture & Design (SAD) — Architecture Tradeoff Analysis Method (ATAM)

## 1. Executive Summary & Purpose

The **Architecture Tradeoff Analysis Method (ATAM)** is a rigorous evaluation technique designed to evaluate software architectures against specific quality attribute requirements. This document presents the formal ATAM evaluation for the **Food Microservice** within the **Student Mobility & Lifestyle Platform**, systematically analyzing how architectural decisions satisfy critical quality goals, surface sensitivity points, identify tradeoffs, and mitigate systemic risks.

---

## 2. Quality Attribute Utility Tree

The Utility Tree translates overarching business goals into quantifiable, architecturally significant quality attributes. Each scenario is prioritized across two dimensions: **Importance to the Business (H/M/L)** and **Technical Difficulty / Architectural Impact (H/M/L)**.

| Quality Attribute | Attribute Refinement | Scenario ID | Quality Attribute Scenario | Priority (Biz / Tech) | Architectural Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Availability** | Fault Tolerance / Isolation | **AS-1** | The Transportation service crashes during peak lunch hour. A student browsing dining options or placing a food order experiences zero interruption; transit proximity planning displays fallback stops with a degradation notice. | **(H, H)** | Circuit breaker / 3.5s timeout fallback in `TransportationClient`, non-blocking HTTP client, isolated database storage. |
| **Availability** | Crash Recovery | **AS-2** | A Food backend container restarts abruptly following an out-of-memory event. The container recovers within 5 seconds, connects to PostgreSQL, runs schema checks, and resumes handling HTTP traffic. | **(H, M)** | Multi-stage Docker containerization, health and readiness probes (`/health`, `/health/readiness`), stateless FastAPI process. |
| **Financial Integrity** | Data Consistency | **AS-3** | 100 students concurrently place orders containing items with limited stock. Zero double-spending occurs, inventory never drops below zero, and no floating-point rounding errors appear in totals. | **(H, H)** | Row-level locking (`SELECT ... FOR UPDATE`), atomic decrements, Python `Decimal` with `ROUND_HALF_UP`, PostgreSQL `NUMERIC(10,2)`. |
| **Security** | Authentication & RBAC | **AS-4** | A malicious student attempts to update kitchen order status or forge a pickup confirmation for another student's order. The request is rejected with HTTP 403 Forbidden. | **(H, M)** | HS256 JWT validation, multi-audience support, strict role dependency checks (`require_role("VENDOR")`), vendor ownership verification. |
| **Security** | Pickup Fraud Prevention | **AS-5** | A student attempts to guess counter pickup codes to steal hot meals. The server verifies tokens using HMAC-SHA256, stores only cryptographic hashes, and invalidates codes immediately after single-use handoff. | **(H, M)** | 6-digit cryptographic token generation, HMAC-SHA256 verification against secret salt, state advancement to `COMPLETED`. |
| **Performance** | Response Time | **AS-6** | During peak 12:30 PM lunch break, 500 concurrent users query menu categories and restaurant listings. p95 response time remains under 100 ms. | **(M, M)** | Normalized relational schema with B-tree indexes on `restaurant_id`, `is_active`, and foreign keys; lightweight Pydantic serialization. |
| **Modifiability** | Service Extensibility | **AS-7** | A future semester project introduces an online campus wallet payment gateway. The team integrates the payment method without modifying cart calculation logic or order state transitions. | **(M, L)** | Clean domain layering separating `CartService`, `OrderService`, and payment enum configurations (`PAY_ON_PICKUP`, extensible to `CAMPUS_WALLET`). |

---

## 3. Sensitivity Points

A **Sensitivity Point** is an architectural property or parameter to which a specific quality attribute is highly sensitive:

1. **S-1: Inter-Service HTTP Timeout Threshold (3.5 Seconds)**
   - *Impacted Attributes*: Availability, Latency.
   - *Sensitivity*: Setting the timeout too high (> 10s) causes student client threads to hang when Transportation is degraded. Setting the timeout too low (< 500ms) triggers false-positive fallbacks on transient network spikes. A 3.5-second timeout strikes the optimal balance for campus LAN and container networks.
2. **S-2: Arbitrary-Precision Arithmetic (`Decimal` vs `Float`)**
   - *Impacted Attributes*: Financial Integrity, Performance.
   - *Sensitivity*: Using floating-point representation would improve raw CPU floating-point operations by microseconds but introduces critical rounding anomalies (e.g., ₹120.00000000000003) causing accounting discrepancies and tax audit failures. Strict `Decimal(10, 2)` guarantees absolute financial correctness.
3. **S-3: Multi-Audience JWT Verification Configuration**
   - *Impacted Attributes*: Security, Interoperability.
   - *Sensitivity*: Accepting tokens without verifying the audience exposes the service to confused-deputy cross-service token replay. Enforcing an explicit whitelist `["transportation-service", "food-service", "campus-platform"]` guarantees mutual security without breaking SSO across microservices.

---

## 4. Tradeoff Points

A **Tradeoff Point** is an architectural decision that improves one quality attribute while negatively impacting or constraining another:

1. **T-1: Single-Restaurant Cart Restriction**
   - *Tradeoff*: Usability / Feature Richness vs. Operational Consistency & Kitchen Isolation.
   - *Analysis*: Allowing multi-restaurant checkout in a single cart would provide convenience to students ordering from multiple stalls simultaneously. However, it requires distributed 2-phase commits, split orders, multiple pickup passes, independent kitchen prep timelines, and partial cancellation handling. Restricting each cart to a single kitchen guarantees ACID consistency and simplified physical counter handoffs.
2. **T-2: Pay-on-Pickup vs. Simulated Online Payment Gateway**
   - *Tradeoff*: Digital Automation vs. Realistic Engineering Integrity.
   - *Analysis*: Implementing a mock third-party payment gateway creates artificial failure modes, fake success callbacks, and unverified card handling. Adopting a verified **Pay on Pickup** model reflects real campus cafeteria operations, simplifies student workflows, and shifts the verification focus to counter pickup security tokens.
3. **T-3: Synchronous REST with Circuit-Breaker Fallback vs. Message Broker (Kafka/RabbitMQ)**
   - *Tradeoff*: Infrastructure Simplicity & Real-Time Querying vs. Decoupled Asynchronous Messaging.
   - *Analysis*: Introducing an event broker (Kafka or RabbitMQ) increases operational overhead, Docker memory footprint, and maintenance complexity for a university microservice project. Synchronous REST with strict timeouts and resilient fallbacks satisfies all integration requirements within budget.

---

## 5. Architectural Risks, Non-Risks & Mitigations

| Category | Description | Severity | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| **Risk R-1** | Accidental coupling to Transportation database or models during rapid feature development. | High | Strict repository isolation; Food backend has its own `db/session.py` connecting only to `food_db` (port 5433). Zero imports from `services/transportation`. Verified via automated CI checks. |
| **Risk R-2** | Concurrency race condition on inventory decrement during lunch rush flashes. | High | Enforce atomic SQL decrements (`WHERE inventory_count >= :qty`) within serializable/read-committed transaction blocks. Tested via `test_database_transactions.py`. |
| **Risk R-3** | Duplicate order submission caused by double-clicking the checkout button on mobile networks. | Medium | Client-generated idempotency keys checked atomically before order creation. Duplicate submissions return the existing order safely. |
| **Non-Risk NR-1** | Transportation service downtime crashing Food service. | Negligible | Verified via unit and integration tests; `TransportationClient` catches network exceptions and returns `UNAVAILABLE` fallback data seamlessly. |
| **Non-Risk NR-2** | Memory footprint of local multi-service development. | Low | Food microservice Docker container uses lightweight `python:3.11-slim` image and Alpine-based PostgreSQL, consuming < 150MB of RAM. |
