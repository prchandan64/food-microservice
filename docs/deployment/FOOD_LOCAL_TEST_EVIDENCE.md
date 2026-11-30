# Campus Food Microservice — Local Testing & Deployment Evidence
**Captured:** 2026-11-30 | **Branch:** `feature/food-service` | **Workspace:** `C:\Users\Prcha\Downloads\student-mobility-lifestyle-platform-official`

---

## 1. Automated Backend Test Suite (`pytest`)
- **Suite Composition:** 22 tests across 6 test modules (`test_api_endpoints.py`, `test_database_transactions.py`, `test_pickup_verification_and_security.py`, `test_transportation_integration.py`, `test_unit_calculations.py`, `test_vendor_and_admin.py`).
- **Pass Rate:** **22 passed, 0 failed (100% pass rate)**.
- **SQLite In-Memory Execution:**
  - Command: `docker exec food-prod-backend python -m pytest tests/ -v`
  - Result: `22 passed, 32 warnings in 7.96s`
- **PostgreSQL 16 Isolated Container Execution (`food_ci_test_db`):**
  - Command: `docker exec -e TEST_DATABASE_URL="postgresql+psycopg2://postgres:postgrespassword@food-postgres:5432/food_ci_test_db" food-prod-backend python -m pytest tests/ -v`
  - Result: `22 passed, 32 warnings in 8.42s`
  - Production `food_db` preserved with zero modifications or data pollution.
- **New Tests Added for Criterion 13:**
  - `test_pickup_pin_failed_attempt_lockout`: Verifies persistent 5-attempt rate-limiting on 6-digit pickup PINs. Student role rejected immediately (403); vendor wrong attempts persistently tracked; 6th attempt locked with 429 Too Many Requests.
  - `test_production_security_guards_and_demo_auth`: Verifies settings validation rejects insecure secrets in production and requires 32+ character keys.
  - `test_demo_login_disabled_behavior`: Verifies endpoints correctly enforce `ENABLE_DEMO_LOGIN=False` (403 on demo-login, 403 on personas, 401 on `dev_` mock tokens, 403 on demo credentials).

## 2. Python Static Analysis (Ruff)
- **Command:** `.\.venv\Scripts\ruff.exe check --select E9,F63,F7,F82,F821 services/food`
- **Result:** Exit code `0` (`All checks passed!`, 0 errors).

## 3. Frontend TypeScript & Production Build
- **Command:** `npm.cmd --prefix frontend run build` (`tsc -b && vite build`)
- **Result:** Exit code `0`, `✓ 1612 modules transformed`, `✓ built in 6.20s`
  - `dist/index.html` (`0.47 kB` │ gzip: `0.30 kB`)
  - `dist/assets/index-CEvJWT0Z.css` (`91.06 kB` │ gzip: `21.66 kB`)
  - `dist/assets/index-CpODJ-IY.js` (`755.90 kB` │ gzip: `186.75 kB`)

## 4. GitHub Actions Workflow Syntax Validation (`actionlint`)
- **Command:** `.\.venv\Scripts\actionlint.exe .github/workflows/ci.yml .github/workflows/food-cd.yml`
- **Result:** Exit code `0` (0 errors, 0 warnings).

## 5. Production Docker Stack Verification (`docker-compose.food.prod.yml`)
- **Containers Running & Healthy:**
  - `food-prod-postgres` (`postgres:16-alpine`) — `Up (healthy)`, port `5432` internal only (NO HOST EXPOSURE)
  - `food-prod-backend` (`campus-food-backend:latest`) — `Up (healthy)`, non-root user `fooduser` (`uid=100`), port `8001` internal only (NO HOST EXPOSURE)
  - `food-prod-frontend` (`campus-food-frontend:latest`) — `Up (healthy)`, port `80` internal only (NO HOST EXPOSURE)
  - `food-prod-caddy` (`caddy:2-alpine`) — `Up`, ports `80:80`, `443:443` (Public Reverse Proxy Gateway)
- **Measured Resource Footprint (`docker stats --no-stream`):**
  - `food-prod-postgres`: ~59.5 MiB RAM
  - `food-prod-backend`: ~125.0 MiB RAM
  - `food-prod-frontend`: ~13.6 MiB RAM
  - `food-prod-caddy`: ~50.6 MiB RAM
  - **Total Stack Memory:** **~248.7 MiB RAM** (Sub-250 MiB footprint, fits within 1.0 GB instance envelope)
- **Live HTTP Endpoint Verification (via Caddy on `http://localhost:80`):**
  - `GET /health` -> `{"service":"campus-food-service","status":"UP","environment":"production","database":"HEALTHY","tables_count":13,"transit_integration":{"target_url":"http://transportation-backend:8000","timeout_seconds":1.5}}`
  - `GET /health/readiness` -> `{"status":"READY"}`
  - `GET /api/v1/food/restaurants` -> `HTTP 200`
  - `GET /food` -> `HTTP 200` (Vite SPA)
  - `GET /docs` -> `HTTP 200` (Swagger UI, 44 routes)

## 6. Database Migrations Verification
- **Alembic Migrations Applied:**
  - `001_initial_food_schema`: Core 13-table normalized schema.
  - `002_vidyashilp_locations`: Campus classification & geolocation fields.
  - `003_pickup_lockout`: Persistent `failed_pickup_attempts` integer column on `food_orders`.
- **Target Database Status:** Version `003_pickup_lockout` verified on PostgreSQL 16.

## 7. Final Live Browser E2E Verification (`http://localhost/food`)
- **Persona Switching & Faculty Demo:** Verified one-click switching across Student (`Alex Chen`), Vendor (`Chef Rajesh Sharma`), and Admin (`Sarah Jenkins`).
- **Directory, Menu, Cart & Checkout:** Verified 12 restaurants, category/diet filtering, cart decimal calculations (`₹75.00 + ₹3.75 GST + ₹5.00 packaging = ₹83.75`), and order creation (`FD-2026-1006`, 6-digit PIN `596279`).
- **Order Lifecycle & Pickup Verification:** Progressed `FD-2026-1006` through `PLACED -> ACCEPTED -> PREPARING -> READY -> COMPLETED` (`PAID_ON_PICKUP`) using PIN `596279`.
- **Verified Reviews, AI Recommendations & Transit:** Submitted 5-star verified review; verified dynamic MCA-SE recommendation recalculation (`100%` Central Canteen, `90%` Shilp Café); verified `/food/pickup` standalone campus shuttle stops and `/food/map` Leaflet pins.
- **Console & Network:** Zero unhandled JavaScript console errors and zero failed network requests (`404`/`5xx`).
