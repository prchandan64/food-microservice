# Software Architecture & Design (SAD) — Food Microservice API Specification

## 1. Architecture Overview & REST Interface Design

The Food Microservice provides an autonomous, production-grade REST API architecture operating under `/api/v1/food` (with root diagnostics under `/health` and interactive documentation under `/docs`).

### A. Architectural Scope & 44 Verified OpenAPI Routes
The microservice exposes exactly **44 distinct OpenAPI route paths** partitioned into **Eight Decoupled Business Domains**:
1. **Authentication & Evaluation Personas** (4 routes: demo-login, login, me, personas)
2. **Restaurants & Catalogs** (5 routes: list/filter, slug lookup, detail, menu, reviews)
3. **Shopping Cart Management** (5 routes: get cart, clear cart, add item, update quantity, remove item)
4. **Orders & Counter Pickup Verification** (7 routes: checkout, list orders, my-orders, order detail, cancel, reviews, status update, verify-pickup)
5. **Vendor Kitchen Operations** (10 routes: list orders, order status, verify pickup, stall application, category CRUD, item CRUD, sales summary, profile update)
6. **Platform Administration & Governance** (6 routes: pending applications, review application, platform overview, restaurant active toggle, vendor assignment, pickup lockout unlock)
7. **Explainable AI Recommendations** (2 routes: POST with personalized payload, GET with query parameters)
8. **Transit Proximity Integration** (3 routes: live/fallback transit stops, stop-to-restaurant proximity, restaurant-to-stop proximity)
*Plus 4 Root Diagnostics & Health Probes* (`/`, `/health`, `/health/liveness`, `/health/readiness`).

### B. HTTP Methods & Semantic Operation Matrix
- **`GET`** (Safe, Idempotent Queries): Catalog browsing, active cart retrieval, order tracking, sales analytics, recommendations query.
- **`POST`** (Resource Creation & Cryptographic Actions): Adding cart items, idempotent order checkout, 6-digit HMAC pickup verification, stall onboarding applications, review submissions.
- **`PUT`** (Full Resource Updates & State Replacements): Cart item quantity adjustments, menu item profile updates, restaurant active status toggles.
- **`DELETE`** (Resource Removal): Single cart item deletion, clearing entire shopping cart, category/menu item removals.

### C. Input Validation & Schema Constraints
- **Pydantic v2 DTO Layer**: Request bodies and responses are strictly enforced through typed schemas (`app/schemas/`).
- **Constraint Limits**: Numerical bounds enforced at API boundary (e.g., `limit: Query(10, ge=1, le=50)`, `quantity: Field(1, ge=1, le=20)`, `price: Field(..., gt=0)`).
- **Type Coercion & Schema Rejection**: Malformed payloads or invalid UUID strings are rejected automatically with **HTTP 422 Unprocessable Entity** prior to reaching database transactions.

### D. Standardized Error Handling & Status Codes
- `200 OK`: Successful resource retrieval or state change.
- `201 Created`: Successful creation of order, cart item, or onboarding application.
- `400 Bad Request`: Domain logic violation (e.g., invalid 6-digit pickup code, illegal order state transition).
- `401 Unauthorized`: Missing, expired, or malformed Bearer JWT token.
- `403 Forbidden`: RBAC authorization violation or cross-tenant data access attempt.
- `404 Not Found`: Entity identifier does not exist in `food_db`.
- `409 Conflict`: Multi-kitchen cart violation (attempting to add items from Kitchen B when cart holds items from Kitchen A).
- `422 Unprocessable Entity`: Request validation failure.
- `5xx Isolation`: Circuit-breaker protected; external integration failure gracefully degrades to fallback status instead of raising 500 errors.

---

## 2. Authentication & Dedicated Session Endpoints

All endpoints are served under `/api/v1/food` (or root health routes `/health`).

### Authorization Header
Endpoints marked **[Authenticated]** require a valid HS256 Bearer JWT:
```http
Authorization: Bearer <food_auth_token>
```
Supported audiences: `["food-service", "transportation-service", "campus-platform"]`.

### Dedicated Food Microservice Auth Routes

#### `POST /api/v1/food/auth/demo-login`
Instant 1-click evaluation login for academic grading without typing passwords.
- **Access**: Public
- **Request Body**:
```json
{
  "persona": "student_alex"
}
```
*Valid personas*: `student_alex`, `student_maya`, `vendor_chef`, `admin_sarah`.
- **Response**: `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user_id": "11111111-1111-4111-a111-111111111111",
  "email": "alex.chen@university.edu",
  "full_name": "Alex Chen",
  "role": "STUDENT",
  "student_reference": "STD-2026-001"
}
```

#### `GET /api/v1/food/auth/me`
Fetches active user profile from Bearer token claims.
- **Access**: Authenticated

#### `GET /api/v1/food/auth/personas`
Returns catalog of evaluation personas with roles and descriptions.
- **Access**: Public

### Standard Error Response Format
```json
{
  "detail": "Error description message explaining root cause"
}
```

---

## 3. Health & Readiness Probes

### `GET /health`
Returns broad service availability status.
- **Access**: Public
- **Response**: `200 OK`
```json
{
  "service": "food-service",
  "status": "UP",
  "environment": "development",
  "version": "1.0.0"
}
```

### `GET /health/liveness`
Kubernetes/Docker liveness check verifying the ASGI event loop is responsive.
- **Access**: Public
- **Response**: `200 OK`
```json
{ "status": "ALIVE" }
```

### `GET /health/readiness`
Deep health probe testing connectivity to the PostgreSQL `food_db` instance.
- **Access**: Public
- **Response**: `200 OK` (or `503 Service Unavailable` if database is down)
```json
{
  "status": "READY",
  "database": "CONNECTED",
  "service": "food-service"
}
```

---

## 4. Restaurant Discovery Endpoints

### `GET /api/v1/food/restaurants`
Query campus dining halls and food stalls with optional filters.
- **Access**: Public
- **Query Parameters**:
  - `query` (optional string): Keyword search in name, description, cuisine.
  - `cuisine` (optional string): Filter by cuisine (e.g. `South Indian`, `North Indian`, `Cafeteria`).
  - `dietary_type` (optional string): `VEG` or `NON_VEG`.
  - `max_price` (optional decimal): Maximum item price.
  - `is_open` (optional boolean): Filter currently open kitchens.
- **Response**: `200 OK`
```json
[
  {
    "restaurant_id": "c1a2b3c4-0000-0000-0000-000000000001",
    "name": "Spice Kitchen & Thali Express",
    "slug": "spice-kitchen",
    "description": "Authentic North & South Indian regional thalis",
    "cuisine_type": "North Indian",
    "building_location": "Student Activity Center (SAC) - Food Court Stall 1",
    "is_pure_veg": false,
    "rating_average": 4.60,
    "review_count": 18,
    "is_active": true,
    "is_accepting_orders": true,
    "operating_hours": [
      { "day_of_week": 0, "open_time": "08:00:00", "close_time": "22:00:00", "is_closed": false }
    ],
    "bus_stop_associations": [
      { "bus_stop_id": "b0000000-0000-0000-0000-000000000001", "stop_name": "Student Activity Center Stop", "walking_distance_meters": 120, "walking_time_minutes": 2 }
    ]
  }
]
```

### `GET /api/v1/food/restaurants/{slug}`
Retrieve full restaurant details by slug or UUID.
- **Access**: Public
- **Response**: `200 OK` (or `404 Not Found`)

### `GET /api/v1/food/restaurants/{restaurant_id}/menu`
Retrieve categorized menu items for a specific restaurant.
- **Access**: Public
- **Response**: `200 OK`
```json
[
  {
    "category_id": "d1a2b3c4-0000-0000-0000-000000000001",
    "name": "Thalis & Combos",
    "description": "Hearty student meals",
    "display_order": 1,
    "items": [
      {
        "item_id": "e1a2b3c4-0000-0000-0000-000000000001",
        "name": "Deluxe Veg Thali",
        "price": 120.00,
        "dietary_type": "VEG",
        "is_available": true,
        "inventory_count": 40,
        "preparation_time_minutes": 10,
        "spice_level": "MEDIUM"
      }
    ]
  }
]
```

---

## 4. Shopping Cart Endpoints

### `GET /api/v1/food/cart`
Retrieve the authenticated student's active shopping cart with calculated totals.
- **Access**: Authenticated (STUDENT)
- **Response**: `200 OK`
```json
{
  "cart_id": "a0000000-0000-0000-0000-000000000001",
  "user_id": "00000000-0000-0000-0000-000000000001",
  "restaurant_id": "c1a2b3c4-0000-0000-0000-000000000001",
  "restaurant_name": "Spice Kitchen & Thali Express",
  "items": [
    {
      "cart_item_id": "f0000000-0000-0000-0000-000000000001",
      "item_id": "e1a2b3c4-0000-0000-0000-000000000001",
      "quantity": 2,
      "special_instructions": "Extra pickle please",
      "subtotal": 240.00
    }
  ],
  "subtotal_amount": 240.00,
  "tax_amount": 12.00,
  "fee_amount": 5.00,
  "total_amount": 257.00,
  "total_items_count": 2
}
```

### `POST /api/v1/food/cart/items`
Add a menu item to the cart. If the item belongs to a different restaurant, returns `409 Conflict`.
- **Access**: Authenticated (STUDENT)
- **Request Body**:
```json
{
  "item_id": "e1a2b3c4-0000-0000-0000-000000000001",
  "quantity": 2,
  "special_instructions": "Less spicy"
}
```
- **Responses**: `200 OK` | `400 Bad Request` | `409 Conflict`

### `PUT /api/v1/food/cart/items/{item_id}`
Update item quantity (0 removes the item).

### `DELETE /api/v1/food/cart/items/{item_id}`
Remove a single item from the cart.

### `DELETE /api/v1/food/cart`
Clear all items and reset restaurant association.

---

## 6. Orders & Counter Pickup Endpoints

### `POST /api/v1/food/orders/checkout`
Submit cart as a real order using Pay on Pickup.
- **Access**: Authenticated (STUDENT)
- **Request Body**:
```json
{
  "special_instructions": "Pick up after lecture at 1:15 PM",
  "idempotency_key": "c3a1e2f4-7b89-4d10-8512-32a184e90812"
}
```
- **Response**: `201 Created`
```json
{
  "order_id": "7a8b9c0d-1111-2222-3333-444455556666",
  "order_number": "ORD-20261124-7890",
  "restaurant_id": "c1a2b3c4-0000-0000-0000-000000000001",
  "restaurant_name": "Spice Kitchen & Thali Express",
  "status": "PLACED",
  "subtotal_amount": 240.00,
  "tax_amount": 12.00,
  "fee_amount": 5.00,
  "total_amount": 257.00,
  "payment_method": "PAY_ON_PICKUP",
  "payment_status": "PENDING",
  "pickup_code": "742918",
  "placed_at": "2026-11-24T01:15:00Z"
}
```

### `GET /api/v1/food/orders`
List orders placed by the authenticated student.

### `GET /api/v1/food/orders/{order_id}`
Retrieve single order details with item breakdown and audit log.

### `POST /api/v1/food/orders/{order_id}/cancel`
Cancel an order if still in `PLACED` state (restores stock).

### `POST /api/v1/food/orders/{order_id}/reviews`
Submit a star rating (1-5) and comment after order reaches `COMPLETED` state.

---

## 7. Recommendations Endpoints

### `POST /api/v1/food/recommendations/`
Execute the Multi-Criteria Academic Scoring Engine (MCA-SE) with personalized student context and dynamic preferences.
- **Access**: Authenticated (Requires Bearer Token: STUDENT, VENDOR, or ADMIN)
- **Query Parameters**:
  - `limit` (integer, optional, default: 10, min: 1, max: 50)
- **Request Body (`RecommendationRequest`)**:
```json
{
  "dietary_preference": "VEG",
  "cuisine_preference": "South Indian",
  "max_budget": 80.00,
  "max_prep_time_minutes": 20
}
```
- **Response**: `200 OK (`RecommendationResponse`)`
```json
{
  "total_recommendations": 10,
  "algorithm": "Explainable Multi-Criteria Academic Scoring Engine (MCA-SE)",
  "recommendations": [
    {
      "restaurant": {
        "restaurant_id": "c1a2b3c4-0000-0000-0000-000000000001",
        "vendor_id": "77777777-7777-4777-a777-777777777777",
        "name": "Vidyashilp Central Canteen (Annapoorna Hall)",
        "slug": "vidyashilp-central-canteen",
        "description": "Main campus dining facility serving nutritious multi-cuisine meals and daily specials.",
        "location": "Central Campus Block A, Ground Floor",
        "cuisine_type": "South Indian & Thalis",
        "is_active": true,
        "rating_average": 4.80,
        "total_reviews": 42,
        "created_at": "2026-11-23T19:50:00Z",
        "updated_at": "2026-11-23T19:50:00Z"
      },
      "overall_score": 100.0,
      "reasons": [
        "Offers 14 verified VEG options",
        "Affordable meal options starting at ₹20.00 (under your ₹80.0 budget)",
        "Express turnaround: ready in ~10 minutes",
        "Top campus rated (4.80★ across 42 student reviews)",
        "Based on your previous orders and positive campus history"
      ],
      "suggested_items": [
        {
          "item_id": "e1a2b3c4-0000-0000-0000-000000000001",
          "restaurant_id": "c1a2b3c4-0000-0000-0000-000000000001",
          "category_id": "d1a2b3c4-0000-0000-0000-000000000001",
          "name": "Crispy Medu Vada (2 Pcs)",
          "description": "Golden fried lentil fritters served with coconut chutney and piping hot sambar.",
          "price": 45.00,
          "dietary_type": "VEG",
          "is_available": true,
          "inventory_count": 80,
          "preparation_time_minutes": 5,
          "image_url": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=600",
          "calories": 280,
          "spice_level": "MILD",
          "created_at": "2026-11-23T19:50:00Z",
          "updated_at": "2026-11-23T19:50:00Z"
        }
      ]
    }
  ]
}
```

### `GET /api/v1/food/recommendations/`
Query-parameter variant of the recommendation engine for quick filtering and URL sharing.
- **Access**: Authenticated (Requires Bearer Token)
- **Query Parameters**:
  - `dietary` (string, optional, default: "ANY", values: `VEG`, `NON_VEG`, `VEGAN`, `ANY`)
  - `cuisine` (string, optional, preferred cuisine substring)
  - `max_budget` (decimal, optional, max meal budget in INR)
  - `max_prep_time` (integer, optional, max prep time in minutes)
  - `limit` (integer, optional, default: 10, min: 1, max: 50)
- **Response**: `200 OK (`RecommendationResponse`)` identical to the POST endpoint structure.

---

## 8. Transit-Dining Integration Endpoints

### `GET /api/v1/food/integration/transit-stops`
Retrieve live campus transit bus stops from Transportation microservice via REST, with graceful degradation.
- **Access**: Public
- **Timeout**: 1.5 seconds (`httpx.AsyncClient(timeout=1.5)`)
- **Integration Status Distinctions**:
  - `AVAILABLE`: Returned when the live Transportation microservice (`http://transportation-backend:8000/api/v1/transport/stops`) is running and responds with HTTP 200.
  - `FALLBACK_STANDALONE`: Returned when the Transportation microservice is unreachable, stopped, or times out. Demonstrates circuit-breaker failure isolation.
- **Current Runtime Status**: **`FALLBACK_STANDALONE`** (Transportation backend is currently not running in the isolated Food environment).
- **Provenance Notice**: Fallback stops (`VU-GATE-01`, `VU-NORTH-02`, `VU-DINING-03`) are simulated / standalone fallback campus stop placeholders designed for offline continuity, not externally verified municipal transit infrastructure.
- **Live Response Example (`FALLBACK_STANDALONE`)**: `200 OK`
```json
{
  "status": "FALLBACK_STANDALONE",
  "source_url": "http://transportation-backend:8000/api/v1/transport/stops",
  "stops": [
    {
      "stop_id": "99999999-9999-4999-b999-999999999999",
      "name": "Vidyashilp Campus Main Gate Shuttle Stop",
      "stop_name": "Vidyashilp Campus Main Gate Shuttle Stop",
      "code": "VU-GATE-01",
      "stop_code": "VU-GATE-01",
      "location": "Main Entrance Security Terminal, Bettenahalli",
      "latitude": 13.2201,
      "longitude": 77.5688
    },
    {
      "stop_id": "88888888-8888-4888-b888-888888888888",
      "name": "North Academic Pavilion Bus Bay",
      "stop_name": "North Academic Pavilion Bus Bay",
      "code": "VU-NORTH-02",
      "stop_code": "VU-NORTH-02",
      "location": "Academic Block 2 & Library Courtyard",
      "latitude": 13.2215,
      "longitude": 77.5702
    },
    {
      "stop_id": "77777777-7777-4777-b777-777777777777",
      "name": "Central Dining Commons Transit Point",
      "stop_name": "Central Dining Commons Transit Point",
      "code": "VU-DINING-03",
      "stop_code": "VU-DINING-03",
      "location": "Student Activity Center & Food Court Hub",
      "latitude": 13.2198,
      "longitude": 77.5714
    }
  ],
  "count": 3,
  "error": "Transportation microservice is offline. Using official Vidyashilp campus transit stops."
}
```

### `GET /api/v1/food/integration/stops/{stop_id}/restaurants`
Retrieve active restaurants associated with a selected transit stop, ordered by walking time.
- **Access**: Public
- **Response**: `200 OK (List[RestaurantResponse])`

### `GET /api/v1/food/integration/restaurants/{restaurant_id}/stops`
Retrieve transit stops linked to a specific restaurant.
- **Access**: Public
- **Response**: `200 OK (List[StopAssociationSchema])`

---

## 9. Vendor Portal Endpoints

- `GET /api/v1/food/vendor/restaurants`: Get restaurants assigned to vendor.
- `GET /api/v1/food/vendor/orders`: Live incoming kitchen orders.
- `PATCH /api/v1/food/vendor/orders/{order_id}/status`: Advance state (`ACCEPTED`, `PREPARING`, `READY`, `REJECTED`).
- `POST /api/v1/food/vendor/orders/{order_id}/verify-pickup`: Submit 6-digit code to complete order.
- `POST /api/v1/food/vendor/categories`: Create menu category.
- `POST /api/v1/food/vendor/items`: Create menu item.
- `PATCH /api/v1/food/vendor/items/{item_id}`: Update price, inventory, or availability.
- `GET /api/v1/food/vendor/analytics`: View daily sales, order count, and revenue.
- `POST /api/v1/food/vendor/applications`: Submit new stall application.

---

## 10. Platform Admin Governance Endpoints

- `GET /api/v1/food/admin/applications`: List pending vendor onboarding applications.
- `POST /api/v1/food/admin/applications/{app_id}/review`: Approve or reject application (provisions restaurant on approval).
- `PATCH /api/v1/food/admin/restaurants/{restaurant_id}/status`: Enable/disable restaurant operations.
- `GET /api/v1/food/admin/overview`: Platform-wide dining metrics (orders, gross revenue, active stalls).
- `POST /api/v1/food/admin/orders/{order_id}/unlock`: Securely unlock an order locked by 5-attempt brute-force pickup PIN protection, resetting `failed_pickup_attempts` to 0 and recording an audit trail entry.
