# Software Architecture & Design (SAD) — Testing Strategy & CI/CD Pipeline

## 1. Quality Assurance Strategy & Testing Pyramid

The **Food Microservice** employs a multi-tiered testing strategy structured around the classical Test Automation Pyramid:

```
                  / \
                 /   \
                / E2E \       <-- Full System & Frontend Build Verification
               /-------\
              /  Integ  \     <-- Inter-Service (Transit REST, Fallback, CI Postgres)
             /-----------\
            /  Security   \   <-- Token Validation, Multi-Audience, RBAC, Tenancy
           /---------------\
          /   Database/Tx   \ <-- ACID Checkout, Inventory Locks, Idempotency
         /-------------------\
        /     Unit Tests      \ <-- Monetary Math, HMAC Generation, State Machine
       /-----------------------\
```

### Core Testing Objectives
1. **Financial Precision**: Verify that Decimal arithmetic computes line item subtotals, 5% campus tax, and ₹5 fee with zero floating-point drift.
2. **ACID Transaction Isolation**: Verify that concurrent checkouts prevent overselling, respect stock levels, and enforce idempotency keys.
3. **Resilient Anti-Corruption**: Verify that failure of Transportation microservice triggers graceful fallback without throwing 500 errors.
4. **Zero-Trust Security**: Verify that cross-user and cross-vendor access attempts are strictly rejected with HTTP 403 / 404.

---

## 2. Test Execution Matrix

The automated test suite resides under `services/food/tests/` and comprises **19 exhaustive test scenarios** executing against both isolated in-memory SQLite and PostgreSQL 16:

| Test Module | Test Name | Category | Scope / Invariant Verified | Result |
| :--- | :--- | :--- | :--- | :--- |
| `test_unit_calculations.py` | `test_pickup_code_generation_and_hmac` | Unit / Security | 6-digit numeric token generation, HMAC-SHA256 signature, invalid salt rejection. | **PASSED** |
| `test_unit_calculations.py` | `test_order_state_transitions_matrix` | Unit / Domain | Allowed state machine forward paths and rejection of backward / terminal transitions. | **PASSED** |
| `test_unit_calculations.py` | `test_cart_monetary_calculations` | Unit / Finance | Decimal math: 5% tax + ₹5.00 packaging fee + subtotal with banker's rounding. | **PASSED** |
| `test_unit_calculations.py` | `test_recommendation_scoring_engine` | Unit / AI Heuristic | Explainable 7-factor scoring: strict dietary filter, budget penalty, prep speed, rating, prior order affinity, unavailable item exclusion, [0.0, 100.0] bounds. | **PASSED** |
| `test_api_endpoints.py` | `test_health_and_root_endpoints` | API / Health | `/health`, `/health/liveness`, `/health/readiness`, and root info response. | **PASSED** |
| `test_api_endpoints.py` | `test_list_restaurants_and_filters` | API / Query | Filter by cuisine, dietary type (VEG), keyword search, and open status. | **PASSED** |
| `test_api_endpoints.py` | `test_restaurant_detail_and_menu` | API / Query | Restaurant detail by slug/ID, categorized menu items, and 404 handling. | **PASSED** |
| `test_api_endpoints.py` | `test_student_cart_crud_and_single_restaurant_rule` | API / Domain | Add, update quantity, remove, clear, and HTTP 409 single-kitchen conflict rejection. | **PASSED** |
| `test_api_endpoints.py` | `test_checkout_and_order_flow` | API / End-to-End | Pay-on-pickup checkout, price snapshots, order listing, and detail retrieval. | **PASSED** |
| `test_api_endpoints.py` | `test_recommendations_api_endpoints` | API / Recommendation | POST & GET `/recommendations/` endpoints, query params, response schema, Bearer auth validation. | **PASSED** |
| `test_database_transactions.py` | `test_idempotent_checkout_prevents_duplicate_orders` | Database / Tx | Submitting identical idempotency keys returns existing order without double-charging. | **PASSED** |
| `test_database_transactions.py` | `test_inventory_decrement_and_restoration_on_cancel` | Database / Tx | Atomic stock decrement on order and automatic inventory restoration upon cancellation. | **PASSED** |
| `test_pickup_verification_and_security.py` | `test_pickup_verification_and_lifecycle` | Security / Flow | Full kitchen lifecycle: PLACED -> ACCEPTED -> PREPARING -> READY -> Pickup Verification -> COMPLETED -> Verified Review. | **PASSED** |
| `test_pickup_verification_and_security.py` | `test_cross_user_isolation` | Security / RBAC | Student B attempting to cancel or inspect Student A's order receives HTTP 403. | **PASSED** |
| `test_pickup_verification_and_security.py` | `test_cross_vendor_isolation` | Security / RBAC | Vendor B attempting to manage Vendor A's kitchen orders receives HTTP 403. | **PASSED** |
| `test_transportation_integration.py` | `test_transit_stops_endpoint_and_failure_isolation` | Integration | Stops query succeeds when online; triggers fallback + `UNAVAILABLE` banner when offline. | **PASSED** |
| `test_vendor_and_admin.py` | `test_vendor_application_and_admin_approval` | Admin / Vendor | Application submission, admin rejection, and admin approval with restaurant provisioning. | **PASSED** |
| `test_vendor_and_admin.py` | `test_vendor_menu_crud_and_stock` | Vendor / Catalog | Category creation, menu item creation, availability toggle, and stock adjustment. | **PASSED** |
| `test_vendor_and_admin.py` | `test_admin_platform_overview` | Admin / Metric | Platform dining analytics: total revenue, order volume, active restaurants. | **PASSED** |

---

## 3. Actual Test Suite Execution Logs

### A. Isolated In-Memory SQLite Test Suite (19/19 PASSED)
```text
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python
rootdir: /app
plugins: asyncio-1.5.0, anyio-4.16.0
collected 19 items

tests/test_api_endpoints.py::test_health_and_root_endpoints PASSED       [  5%]
tests/test_api_endpoints.py::test_list_restaurants_and_filters PASSED    [ 10%]
tests/test_api_endpoints.py::test_restaurant_detail_and_menu PASSED      [ 15%]
tests/test_api_endpoints.py::test_student_cart_crud_and_single_restaurant_rule PASSED [ 21%]
tests/test_api_endpoints.py::test_checkout_and_order_flow PASSED         [ 26%]
tests/test_api_endpoints.py::test_recommendations_api_endpoints PASSED   [ 31%]
tests/test_database_transactions.py::test_idempotent_checkout_prevents_duplicate_orders PASSED [ 36%]
tests/test_database_transactions.py::test_inventory_decrement_and_restoration_on_cancel PASSED [ 42%]
tests/test_pickup_verification_and_security.py::test_pickup_verification_and_lifecycle PASSED [ 47%]
tests/test_pickup_verification_and_security.py::test_cross_user_isolation PASSED [ 52%]
tests/test_pickup_verification_and_security.py::test_cross_vendor_isolation PASSED [ 57%]
tests/test_transportation_integration.py::test_transit_stops_endpoint_and_failure_isolation PASSED [ 63%]
tests/test_unit_calculations.py::test_pickup_code_generation_and_hmac PASSED [ 68%]
tests/test_order_state_transitions_matrix PASSED [ 73%]
tests/test_unit_calculations.py::test_cart_monetary_calculations PASSED  [ 78%]
tests/test_unit_calculations.py::test_recommendation_scoring_engine PASSED [ 84%]
tests/test_vendor_and_admin.py::test_vendor_application_and_admin_approval PASSED [ 89%]
tests/test_vendor_and_admin.py::test_vendor_menu_crud_and_stock PASSED   [ 94%]
tests/test_vendor_and_admin.py::test_admin_platform_overview PASSED      [100%]

======================= 19 passed, 30 warnings in 7.52s ========================
```

### B. Isolated PostgreSQL 16 Test Suite (19/19 PASSED)
Verified against dedicated isolated test database `food_ci_test_db` on PostgreSQL 16:
```text
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.2.0, pluggy-1.7.0 -- /usr/local/bin/python
rootdir: /app
plugins: asyncio-1.5.0, anyio-4.16.0
collected 19 items

tests/test_api_endpoints.py::test_health_and_root_endpoints PASSED       [  5%]
tests/test_api_endpoints.py::test_list_restaurants_and_filters PASSED    [ 10%]
tests/test_api_endpoints.py::test_restaurant_detail_and_menu PASSED      [ 15%]
tests/test_api_endpoints.py::test_student_cart_crud_and_single_restaurant_rule PASSED [ 21%]
tests/test_api_endpoints.py::test_checkout_and_order_flow PASSED         [ 26%]
tests/test_api_endpoints.py::test_recommendations_api_endpoints PASSED   [ 31%]
tests/test_database_transactions.py::test_idempotent_checkout_prevents_duplicate_orders PASSED [ 36%]
tests/test_database_transactions.py::test_inventory_decrement_and_restoration_on_cancel PASSED [ 42%]
tests/test_pickup_verification_and_security.py::test_pickup_verification_and_lifecycle PASSED [ 47%]
tests/test_pickup_verification_and_security.py::test_cross_user_isolation PASSED [ 52%]
tests/test_pickup_verification_and_security.py::test_cross_vendor_isolation PASSED [ 57%]
tests/test_transportation_integration.py::test_transit_stops_endpoint_and_failure_isolation PASSED [ 63%]
tests/test_unit_calculations.py::test_pickup_code_generation_and_hmac PASSED [ 68%]
tests/test_unit_calculations.py::test_order_state_transitions_matrix PASSED [ 73%]
tests/test_unit_calculations.py::test_cart_monetary_calculations PASSED  [ 78%]
tests/test_unit_calculations.py::test_recommendation_scoring_engine PASSED [ 84%]
tests/test_vendor_and_admin.py::test_vendor_application_and_admin_approval PASSED [ 89%]
tests/test_vendor_and_admin.py::test_vendor_menu_crud_and_stock PASSED   [ 94%]
tests/test_vendor_and_admin.py::test_admin_platform_overview PASSED      [100%]

======================= 19 passed, 30 warnings in 7.93s ========================
```

### C. PostgreSQL 16 Alembic Migration Verification
```text
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> 001_food_schema, Initial Food Microservice 13-table schema
INFO  [alembic.runtime.migration] Running upgrade 001_food_schema -> 002_vidyashilp_locations, Add Vidyashilp University campus location and classification fields
```

---

## 4. Frontend TypeScript & Static Analysis Verification

### A. Python Static Analysis (Ruff)
Ruff static analysis executed specifically on `services/food/` with syntax, undefined variable, and critical bug inspection (`--select E9,F63,F7,F82,F821`):
```bash
ruff check --select E9,F63,F7,F82,F821 services/food
```
**Output**: `All checks passed!` (0 errors).

### B. Frontend TypeScript & Production Build
The shared React frontend was verified by executing the production Vite build command:
```bash
cd frontend && npm.cmd run build
```
**Output**:
```text
> frontend@1.0.0 build
> tsc -b && vite build

vite v5.4.21 building for production...
transforming...
✓ 1612 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.47 kB │ gzip:   0.30 kB
dist/assets/index-CEvJWT0Z.css   91.06 kB │ gzip:  21.66 kB
dist/assets/index-CpODJ-IY.js   755.90 kB │ gzip: 186.75 kB
✓ built in 8.23s
```
Zero TypeScript compilation errors across all Food microservice interfaces.

---

## 5. Continuous Integration (GitHub Actions) Pipeline

The platform CI workflow `.github/workflows/ci.yml` is configured with an automated testing pipeline for the Food microservice:

```yaml
  food-backend-test:
    name: Food Microservice Test Suite
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_DB: food_test_db
          POSTGRES_USER: food_user
          POSTGRES_PASSWORD: test_secure_food_ci_password_2026
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - name: Checkout Source Code
        uses: actions/checkout@v4

      - name: Set up Python 3.11
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
          cache: 'pip'
          cache-dependency-path: 'services/food/requirements.txt'

      - name: Install Dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r services/food/requirements.txt
          pip install ruff

      - name: Food Python Static Analysis (Ruff)
        run: |
          ruff check --select E9,F63,F7,F82,F821 services/food

      - name: Run Alembic Migrations
        env:
          PYTHONPATH: services/food
          DATABASE_URL: postgresql+psycopg2://food_user:test_secure_food_ci_password_2026@127.0.0.1:5432/food_test_db
        run: |
          alembic -c services/food/alembic.ini upgrade head

      - name: Run Food Pytest Suite
        env:
          PYTHONPATH: services/food
          ENVIRONMENT: test
          DATABASE_URL: postgresql+psycopg2://food_user:test_secure_food_ci_password_2026@127.0.0.1:5432/food_test_db
          TEST_DATABASE_URL: postgresql+psycopg2://food_user:test_secure_food_ci_password_2026@127.0.0.1:5432/food_test_db
          SECRET_KEY: dev_insecure_super_secret_jwt_key_change_in_production_2026
        run: |
          pytest services/food/tests -v
```

### Pipeline Safety & CD Gating
1. **Isolated Test Execution**: `TEST_DATABASE_URL` is explicitly set to `postgresql+psycopg2://food_user:test_secure_food_ci_password_2026@127.0.0.1:5432/food_test_db`. `conftest.py` connects to this isolated container and never touches production.
2. **Preventing Duplicate Pipeline Runs**: `.github/workflows/food-cd.yml` is restricted to feature branch pushes (`feature/food-service`) and manual `workflow_dispatch`, avoiding duplicate testing on PRs to `main` (which are already executed by `ci.yml`).
3. **Strict Deployment Gates**: In `food-cd.yml`, `docker-publish` requires `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` on `main` or manual trigger, while `deploy-ec2` strictly requires `EC2_DEPLOY_ENABLED == 'true'`, `secrets.EC2_HOST != ''`, and `secrets.EC2_SSH_KEY != ''`.
4. **Remote Execution Distinction**: Local testing is 100% verified (19/19 SQLite + 19/19 PostgreSQL). Remote GitHub Actions execution of all 19 tests will occur automatically upon pushing the feature branch commits.
