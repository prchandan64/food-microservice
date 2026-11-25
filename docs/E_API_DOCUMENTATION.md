# Software Architecture & Design (SAD) — Food Microservice API Specification

All Food endpoints are served under `/api/v1/food` (or root health routes `/health`).

---

## 1. Authentication & Dedicated Session Endpoints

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

## 2. Health & Readiness Probes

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

## 3. Restaurant Discovery Endpoints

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

## 5. Orders & Counter Pickup Endpoints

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

## 6. Recommendations Endpoints

### `POST /api/v1/food/recommendations`
Execute the Multi-Criteria Academic Scoring Engine (MCA-SE).
- **Access**: Public / Authenticated
- **Request Body**:
```json
{
  "dietary_preference": "VEG",
  "preferred_cuisine": "North Indian",
  "max_budget": 150.00,
  "max_prep_time_minutes": 15
}
```
- **Response**: `200 OK`
```json
[
  {
    "restaurant_id": "c1a2b3c4-0000-0000-0000-000000000001",
    "name": "Spice Kitchen & Thali Express",
    "cuisine_type": "North Indian",
    "rating_average": 4.60,
    "match_score": 92.5,
    "reasons": [
      "North Indian cuisine matches your selection",
      "Vegetarian options available within your criteria",
      "Average meal cost ₹120.00 is well under your budget limit",
      "Fast preparation (10 mins) fits your schedule"
    ]
  }
]
```

---

## 7. Transit-Dining Integration Endpoints

### `GET /api/v1/food/integration/transit-stops`
Retrieve transit stops mapped to nearby campus kitchens with failure isolation.
- **Access**: Public
- **Response**: `200 OK`
```json
{
  "integration_status": "ONLINE",
  "source": "transportation-service",
  "stops": [
    {
      "bus_stop_id": "b0000000-0000-0000-0000-000000000001",
      "stop_name": "Student Activity Center Stop",
      "nearby_restaurants": [
        {
          "restaurant_id": "c1a2b3c4-0000-0000-0000-000000000001",
          "name": "Spice Kitchen & Thali Express",
          "walking_distance_meters": 120,
          "walking_time_minutes": 2
        }
      ]
    }
  ]
}
```

---

## 8. Vendor Portal Endpoints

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

## 9. Platform Admin Governance Endpoints

- `GET /api/v1/food/admin/applications`: List pending vendor onboarding applications.
- `POST /api/v1/food/admin/applications/{app_id}/review`: Approve or reject application (provisions restaurant on approval).
- `PATCH /api/v1/food/admin/restaurants/{restaurant_id}/status`: Enable/disable restaurant operations.
- `GET /api/v1/food/admin/overview`: Platform-wide dining metrics (orders, gross revenue, active stalls).
