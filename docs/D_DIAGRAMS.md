# Software Architecture & Design (SAD) — UML & Architecture Diagrams

This document contains the complete suite of visual architectural diagrams for the **Food Microservice** within the **Student Mobility & Lifestyle Platform**, modeled in standard Mermaid notation.

---

## 1. Use Case Diagram

```mermaid
flowchart LR
    subgraph Actors
        Student["Alex Chen / Maya Patel (Student)"]
        Vendor["Chef Rajesh Sharma (Vendor)"]
        Admin["Sarah Jenkins (Admin)"]
    end

    subgraph Food_Microservice["Food Microservice System Boundary (Vidyashilp Campus)"]
        UC1["Browse & Filter Menus (Inside/Outside Campus)"]
        UC_Map["Explore OpenStreetMap Campus Directory"]
        UC2["Manage Cart (Single-Kitchen Conflict Gate)"]
        UC3["Checkout with Pay on Pickup"]
        UC4["View Live Order Status & 6-Digit OTP"]
        UC5["Submit Verified Order Review"]
        UC6["Find Food by Transit Stop"]
        UC7["Get Explainable Recommendations"]

        UC8["Manage Menu Items & Stock"]
        UC9["Process Kitchen Order Queue"]
        UC10["Verify 6-Digit Counter Pickup (HMAC-SHA256)"]
        UC11["Apply for Food Stall"]

        UC12["Evaluate Stall Applications"]
        UC13["Toggle Restaurant Operational State"]
        UC14["View Platform Food Metrics"]
        UC_Auth["Dedicated Food Auth & Persona Switcher"]
    end

    Student --> UC1
    Student --> UC_Map
    Student --> UC2
    Student --> UC3
    Student --> UC4
    Student --> UC5
    Student --> UC6
    Student --> UC7
    Student --> UC_Auth

    Vendor --> UC8
    Vendor --> UC9
    Vendor --> UC10
    Vendor --> UC11
    Vendor --> UC_Auth

    Admin --> UC12
    Admin --> UC13
    Admin --> UC14
    Admin --> UC_Auth
```

---

## 2. Component Architecture Diagram

```mermaid
flowchart TD
    subgraph Client_Layer["Client Tier (Browser)"]
        SPA["React 18 + TypeScript + Vite SPA"]
    end

    subgraph Ingress_Layer["Reverse Proxy & Gateway"]
        Nginx["Vite Dev Server / Production Nginx Ingress"]
    end

    subgraph Services_Layer["Microservices Tier"]
        subgraph Transportation_Service["Transportation Microservice (Port 8000)"]
            TransitAPI["FastAPI Transport Endpoints"]
            TransitDB[("transit_db (Port 5432)")]
            TransitAPI --> TransitDB
        end

        subgraph Food_Service["Food Microservice (Port 8001)"]
            FoodAPI["FastAPI Food Router (/api/v1/food)"]
            AuthValidator["HS256 Multi-Audience Token Guard"]
            DomainServices["Domain Services (Cart, Order, Vendor, Admin, Recs)"]
            TransitAdapter["TransportationClient (HTTP Anti-Corruption Adapter)"]
            FoodDB[("food_db PostgreSQL (Port 5433)")]

            FoodAPI --> AuthValidator
            FoodAPI --> DomainServices
            DomainServices --> FoodDB
            DomainServices --> TransitAdapter
        end
    end

    SPA -->|"HTTP / (Vite Proxy)"| Nginx
    Nginx -->|"/api/v1/transport"| TransitAPI
    Nginx -->|"/api/v1/food"| FoodAPI
    TransitAdapter -.->|"REST (Timeout 3.5s + Fallback)"| TransitAPI
```

---

## 3. Order Lifecycle State Machine Diagram

```mermaid
stateDiagram-v2
    [*] --> PLACED: Order Submitted (Stock Decremented, Pass Generated)
    PLACED --> ACCEPTED: Vendor Confirms Order
    PLACED --> CANCELLED: Student Cancels (Stock Restored)
    PLACED --> REJECTED: Vendor Declines (Stock Restored)

    ACCEPTED --> PREPARING: Kitchen Starts Cooking
    PREPARING --> READY: Food Packaged & Placed on Pickup Counter
    READY --> COMPLETED: Vendor Verifies 6-Digit Pickup Token

    CANCELLED --> [*]
    REJECTED --> [*]
    COMPLETED --> [*]: Student Eligible to Submit Review
```

---

## 4. End-to-End Student Order & Pickup Sequence

```mermaid
sequenceDiagram
    autonumber
    actor Student as Student (Alex)
    participant UI as React Food Frontend
    participant API as Food API (FastAPI)
    participant Service as Order & Cart Service
    participant DB as Food PostgreSQL
    actor Vendor as Vendor (Chef Marco)

    Student->>UI: Select item and Click "Add to Cart"
    UI->>API: POST /api/v1/food/cart/items (item_id, qty=2)
    API->>Service: Validate single-restaurant rule
    Service->>DB: Upsert CartItem (Subtotal + 5% Tax + ₹5 Fee)
    DB-->>UI: 200 OK (Updated Cart Summary)

    Student->>UI: Proceed to Checkout (Pay on Pickup)
    UI->>API: POST /api/v1/food/orders/checkout (idempotency_key)
    API->>Service: Process checkout transaction
    Service->>DB: Check & Decrement inventory_count
    Service->>DB: Snapshot item prices & Create FoodOrder
    Service->>Service: Generate 6-digit pickup token (HMAC-SHA256)
    Service->>DB: Store pickup token hash & Clear Cart
    DB-->>UI: 201 Created (Order with plain pickup code "742918")

    Vendor->>UI: Open Vendor Kitchen Portal
    UI->>API: GET /api/v1/food/vendor/orders
    API-->>UI: 200 OK (Orders in PLACED state)

    Vendor->>UI: Click "Accept Order"
    UI->>API: PATCH /api/v1/food/vendor/orders/{id}/status (status="ACCEPTED")
    Vendor->>UI: Click "Start Preparing" -> "Mark Ready"
    UI->>API: PATCH status="READY"

    Student->>Vendor: Arrives at Counter and Shows 6-Digit Code "742918"
    Vendor->>UI: Click "Verify Pickup" and Enter "742918"
    UI->>API: POST /api/v1/food/vendor/orders/{id}/verify-pickup
    API->>Service: Compute HMAC-SHA256(code, secret) and Compare
    Service->>DB: Transition state to COMPLETED
    DB-->>UI: 200 OK (Pickup Verified, Meal Handed Over)
```

---

## 5. Food-Transportation Integration Sequence & Failure Isolation

```mermaid
sequenceDiagram
    autonumber
    actor Student as Student (Alex)
    participant UI as Transit-Food Proximity UI
    participant FoodSvc as Food Microservice (Port 8001)
    participant TransitSvc as Transportation Microservice (Port 8000)

    alt Scenario A: Transportation Service Online
        Student->>UI: Open "Pickup & Bus Stops"
        UI->>FoodSvc: GET /api/v1/food/integration/transit-stops
        FoodSvc->>TransitSvc: GET /api/v1/transport/stops (Timeout: 3.5s)
        TransitSvc-->>FoodSvc: 200 OK (Live Transit Stops)
        FoodSvc-->>UI: 200 OK (Live Stops + Associated Campus Restaurants)
        UI-->>Student: Display stops with walking distance (e.g. Brew & Bite - 2 min walk)
    else Scenario B: Transportation Service Degraded / Offline
        Student->>UI: Open "Pickup & Bus Stops"
        UI->>FoodSvc: GET /api/v1/food/integration/transit-stops
        FoodSvc->>TransitSvc: GET /api/v1/transport/stops (Timeout: 3.5s)
        Note over FoodSvc,TransitSvc: ConnectionRefused or Timeout (>3.5s)
        FoodSvc->>FoodSvc: Catch NetworkException -> Activate Fallback Strategy
        FoodSvc-->>UI: 200 OK (status="UNAVAILABLE", Fallback Hub Stops)
        UI-->>Student: Amber Banner: "Transit data temporarily unavailable. Showing offline campus stops."
        Note over Student,UI: Student can still browse restaurants and place orders without crashing!
    end
```

---

## 6. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    RESTAURANTS ||--o{ RESTAURANT_OPERATING_HOURS : has
    RESTAURANTS ||--o{ VENDOR_MEMBERSHIPS : assigned_to
    RESTAURANTS ||--o{ MENU_CATEGORIES : organizes
    RESTAURANTS ||--o{ MENU_ITEMS : prepares
    RESTAURANTS ||--o{ CARTS : current_target
    RESTAURANTS ||--o{ FOOD_ORDERS : receives
    RESTAURANTS ||--o{ RESTAURANT_REVIEWS : reviewed_in
    RESTAURANTS ||--o{ RESTAURANT_BUS_STOP_ASSOCIATIONS : near

    MENU_CATEGORIES ||--o{ MENU_ITEMS : contains
    CARTS ||--o{ CART_ITEMS : holds
    MENU_ITEMS ||--o{ CART_ITEMS : selected_in
    FOOD_ORDERS ||--o{ FOOD_ORDER_ITEMS : contains
    FOOD_ORDERS ||--o{ ORDER_STATUS_HISTORY : tracks
    FOOD_ORDERS ||--o| RESTAURANT_REVIEWS : generates_eligibility

    RESTAURANTS {
        uuid restaurant_id PK
        string name
        string slug UK
        string description
        string building_location
        decimal rating_average
        int review_count
        boolean is_active
        boolean is_accepting_orders
    }

    MENU_ITEMS {
        uuid item_id PK
        uuid restaurant_id FK
        uuid category_id FK
        string name
        decimal price
        string dietary_type
        boolean is_available
        int inventory_count
        int preparation_time_minutes
    }

    CARTS {
        uuid cart_id PK
        uuid user_id UK
        uuid restaurant_id FK
        datetime updated_at
    }

    CART_ITEMS {
        uuid cart_item_id PK
        uuid cart_id FK
        uuid item_id FK
        int quantity
        string special_instructions
    }

    FOOD_ORDERS {
        uuid order_id PK
        string order_number UK
        uuid user_id
        uuid restaurant_id FK
        string status
        decimal subtotal_amount
        decimal tax_amount
        decimal fee_amount
        decimal total_amount
        string payment_method
        string pickup_code_hash
        string idempotency_key UK
        datetime placed_at
    }

    FOOD_ORDER_ITEMS {
        uuid order_item_id PK
        uuid order_id FK
        uuid item_id FK
        string item_name_snapshot
        decimal unit_price_snapshot
        int quantity
        decimal subtotal
    }

    RESTAURANT_APPLICATIONS {
        uuid application_id PK
        uuid applicant_user_id
        string restaurant_name
        string proposed_location
        string status
        text admin_notes
    }
```

---

## 7. Deployment Architecture Diagram

```mermaid
flowchart TD
    subgraph Host_Machine["Host Environment (Developer / CI Runner)"]
        subgraph Docker_Compose["Docker Compose Local Topology"]
            subgraph Frontend_Container["frontend (Nginx Proxy)"]
                WebUI["React 18 Static Build + Nginx (/etc/nginx/conf.d/default.conf)"]
            end

            subgraph Food_Backend_Container["food-backend (FastAPI / Uvicorn)"]
                PyFood["Python 3.11-slim + FastAPI (Port 8001)"]
            end

            subgraph Food_DB_Container["food-postgres (PostgreSQL 15)"]
                DBFood[("food_db (Port 5433)\nVolume: food_postgres_data")]
            end

            subgraph Transit_Backend_Container["transportation-backend"]
                PyTransit["Python 3.11 + FastAPI (Port 8000)"]
            end

            subgraph Transit_DB_Container["transit-postgres (PostgreSQL 15)"]
                DBTransit[("transit_db (Port 5432)\nVolume: postgres_data")]
            end
        end

        Browser["Client Browser (http://localhost:3000)"]
    end

    Browser -->|HTTP Port 3000| WebUI
    WebUI -->|"/api/v1/food/* -> port 8001"| PyFood
    WebUI -->|"/api/v1/transport/* -> port 8000"| PyTransit
    PyFood -->|"TCP:5432 (Internal)"| DBFood
    PyTransit -->|"TCP:5432 (Internal)"| DBTransit
    PyFood -.->|"Internal HTTP: http://transportation-backend:8000"| PyTransit
```
