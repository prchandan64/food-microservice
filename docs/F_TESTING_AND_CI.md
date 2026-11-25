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

The automated test suite resides under `services/food/tests/` and comprises **17 exhaustive test scenarios**:

| Test Module | Test Name | Category | Scope / Invariant Verified | Result |
| :--- | :--- | :--- | :--- | :--- |
| `test_unit_calculations.py` | `test_pickup_code_generation_and_hmac` | Unit / Security | 6-digit numeric token generation, HMAC-SHA256 signature, invalid salt rejection. | **PASSED** |
| `test_unit_calculations.py` | `test_order_state_transitions_matrix` | Unit / Domain | Allowed state machine forward paths and rejection of backward / terminal transitions. | **PASSED** |
| `test_unit_calculations.py` | `test_cart_monetary_calculations` | Unit / Finance | Decimal math: 5% tax + ₹5.00 packaging fee + subtotal with banker's rounding. | **PASSED** |
| `test_api_endpoints.py` | `test_health_and_root_endpoints` | API / Health | `/health`, `/health/liveness`, `/health/readiness`, and root info response. | **PASSED** |
| `test_api_endpoints.py` | `test_list_restaurants_and_filters` | API / Query | Filter by cuisine, dietary type (VEG), keyword search, and open status. | **PASSED** |
| `test_api_endpoints.py` | `test_restaurant_detail_and_menu` | API / Query | Restaurant detail by slug/ID, categorized menu items, and 404 handling. | **PASSED** |
| `test_api_endpoints.py` | `test_student_cart_crud_and_single_restaurant_rule` | API / Domain | Add, update quantity, remove, clear, and HTTP 409 single-kitchen conflict rejection. | **PASSED** |
| `test_api_endpoints.py` | `test_checkout_and_order_flow` | API / End-to-End | Pay-on-pickup checkout, price snapshots, order listing, and detail retrieval. | **PASSED** |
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

## 3. Actual Test Suite Execution Log

```text
============================= test session starts =============================
platform win32 -- Python 3.13.6, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\Prcha\Downloads\student-mobility-lifestyle-platform-official\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\Prcha\Downloads\student-mobility-lifestyle-platform-official
plugins: anyio-4.16.0, asyncio-1.5.0
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collecting ... collected 17 items

services/food/tests/test_api_endpoints.py::test_health_and_root_endpoints PASSED [  5%]
services/food/tests/test_api_endpoints.py::test_list_restaurants_and_filters PASSED [ 11%]
services/food/tests/test_api_endpoints.py::test_restaurant_detail_and_menu PASSED [ 17%]
services/food/tests/test_api_endpoints.py::test_student_cart_crud_and_single_restaurant_rule PASSED [ 23%]
services/food/tests/test_api_endpoints.py::test_checkout_and_order_flow PASSED [ 29%]
services/food/tests/test_database_transactions.py::test_idempotent_checkout_prevents_duplicate_orders PASSED [ 35%]
services/food/tests/test_database_transactions.py::test_inventory_decrement_and_restoration_on_cancel PASSED [ 41%]
services/food/tests/test_pickup_verification_and_security.py::test_pickup_verification_and_lifecycle PASSED [ 47%]
services/food/tests/test_pickup_verification_and_security.py::test_cross_user_isolation PASSED [ 52%]
services/food/tests/test_pickup_verification_and_security.py::test_cross_vendor_isolation PASSED [ 58%]
services/food/tests/test_transportation_integration.py::test_transit_stops_endpoint_and_failure_isolation PASSED [ 64%]
services/food/tests/test_unit_calculations.py::test_pickup_code_generation_and_hmac PASSED [ 70%]
services/food/tests/test_unit_calculations.py::test_order_state_transitions_matrix PASSED [ 76%]
services/food/tests/test_unit_calculations.py::test_cart_monetary_calculations PASSED [ 82%]
services/food/tests/test_vendor_and_admin.py::test_vendor_application_and_admin_approval PASSED [ 88%]
services/food/tests/test_vendor_and_admin.py::test_vendor_menu_crud_and_stock PASSED [ 94%]
services/food/tests/test_vendor_and_admin.py::test_admin_platform_overview PASSED [100%]

======================= 17 passed, 28 warnings in 13.14s =======================
```

---

## 4. Frontend TypeScript & Static Analysis Verification

The shared React frontend was verified by executing the production Vite build command:
```bash
cd frontend && npm.cmd run build
```
**Output**:
```text
> frontend@0.0.0 build
> tsc && vite build

vite v5.4.14 building for production...
transforming...
✓ 1673 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.93 kB │ gzip:  0.49 kB
dist/assets/index-Di1aG503.css   33.24 kB │ gzip:  6.48 kB
dist/assets/index-D78B2L-W.js   366.52 kB │ gzip: 104.91 kB
✓ built in 5.68s
```
Zero TypeScript compilation errors across all new Food pages (`FoodHomePage.tsx`, `RestaurantDetailPage.tsx`, `CartPage.tsx`, `CheckoutPage.tsx`, `OrdersPage.tsx`, `OrderDetailPage.tsx`, `FoodPickupPlanningPage.tsx`, `FoodRecommendationsPage.tsx`, `VendorPortalPage.tsx`, `FoodAdminPage.tsx`).

---

## 5. Continuous Integration (GitHub Actions) Pipeline

The platform CI workflow `.github/workflows/ci.yml` is configured with an automated testing pipeline for the Food microservice:

```yaml
  food-backend-test:
    name: Food Service Tests
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:15-alpine
        env:
          POSTGRES_USER: campus_user
          POSTGRES_PASSWORD: campus_password_secure_2026
          POSTGRES_DB: food_db
        ports:
          - 5433:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: "pip"

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r services/food/requirements.txt
          pip install pytest pytest-asyncio httpx

      - name: Run Alembic migrations
        env:
          DATABASE_URL: postgresql://campus_user:campus_password_secure_2026@localhost:5433/food_db
        run: |
          cd services/food
          alembic upgrade head

      - name: Run Pytest test suite
        env:
          DATABASE_URL: postgresql://campus_user:campus_password_secure_2026@localhost:5433/food_db
          JWT_SECRET_KEY: dev_insecure_super_secret_jwt_key_change_in_production_2026
          PYTHONPATH: services/food
        run: |
          pytest services/food/tests -v
```
All commits and pull requests automatically spin up a dedicated PostgreSQL service container on port 5433, apply the latest Alembic schema migrations, and execute the full test suite.
