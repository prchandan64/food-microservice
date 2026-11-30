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
        SPA["React 19 + TypeScript + Vite SPA"]
    end

    subgraph Ingress_Layer["Reverse Proxy & Gateway"]
        Ingress["Ingress Gateway (Caddy in Prod / Nginx in Group / Vite in Dev)"]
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
            FoodDB[("food_db PostgreSQL (Port 5432 / Host 5433)")]

            FoodAPI --> AuthValidator
            FoodAPI --> DomainServices
            DomainServices --> FoodDB
            DomainServices --> TransitAdapter
        end
    end

    SPA -->|"HTTP /"| Ingress
    Ingress -->|"/api/v1/transport"| TransitAPI
    Ingress -->|"/api/v1/food"| FoodAPI
    TransitAdapter -.->|"REST (Timeout 1.5s + Fallback)"| TransitAPI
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
    actor Vendor as Vendor (Chef Rajesh Sharma)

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
    DB-->>UI: 201 Created (Order with plain pickup code "396143")

    Vendor->>UI: Open Vendor Kitchen Portal
    UI->>API: GET /api/v1/food/vendor/restaurants/{restaurant_id}/orders
    API-->>UI: 200 OK (Orders in PLACED state)

    Vendor->>UI: Click "Accept Order"
    UI->>API: POST /api/v1/food/orders/{id}/status (status="ACCEPTED")
    Vendor->>UI: Click "Start Cooking"
    UI->>API: POST /api/v1/food/orders/{id}/status (status="PREPARING")
    Vendor->>UI: Click "Mark Ready"
    UI->>API: POST /api/v1/food/orders/{id}/status (status="READY_FOR_PICKUP")

    Student->>Vendor: Arrives at Counter and Shows 6-Digit Code "396143"
    Vendor->>UI: Click "Verify Pickup" and Enter "396143"
    UI->>API: POST /api/v1/food/orders/{id}/verify-pickup (pickup_code="396143")
    API->>Service: Compute HMAC-SHA256(code, secret) and Compare
    Service->>DB: Transition status to COMPLETED, payment_status to PAID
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
        FoodSvc->>TransitSvc: GET /api/v1/transport/stops (Timeout: 1.5s)
        TransitSvc-->>FoodSvc: 200 OK (Live Transit Stops)
        FoodSvc-->>UI: 200 OK (Live Stops + Associated Campus Restaurants)
        UI-->>Student: Display stops with walking distance (e.g. Brew & Bite - 2 min walk)
    else Scenario B: Transportation Service Degraded / Offline
        Student->>UI: Open "Pickup & Bus Stops"
        UI->>FoodSvc: GET /api/v1/food/integration/transit-stops
        FoodSvc->>TransitSvc: GET /api/v1/transport/stops (Timeout: 1.5s)
        Note over FoodSvc,TransitSvc: ConnectionRefused or Timeout (>1.5s)
        FoodSvc->>FoodSvc: Catch NetworkException -> Activate Fallback Strategy
        FoodSvc-->>UI: 200 OK (status="UNAVAILABLE", Fallback Hub Stops)
        UI-->>Student: Amber Banner: "Transit data temporarily unavailable. Showing offline campus stops."
        Note over Student,UI: Student can still browse restaurants and place orders without crashing!
    end
```

---

## 6. UML Class Diagram (Domain Models & Domain Services)

```mermaid
classDiagram
    class Restaurant {
        +UUID restaurant_id
        +String name
        +String slug
        +String description
        +String building_location
        +Decimal rating_average
        +Integer review_count
        +Boolean is_active
        +Boolean is_accepting_orders
    }

    class MenuItem {
        +UUID item_id
        +UUID restaurant_id
        +UUID category_id
        +String name
        +Decimal price
        +String dietary_type
        +Boolean is_available
        +Integer inventory_count
        +Integer preparation_time_minutes
        +String spice_level
    }

    class MenuCategory {
        +UUID category_id
        +UUID restaurant_id
        +String name
        +Integer display_order
        +Boolean is_active
    }

    class RestaurantOperatingHours {
        +UUID hours_id
        +UUID restaurant_id
        +Integer day_of_week
        +Time open_time
        +Time close_time
        +Boolean is_closed
    }

    class VendorMembership {
        +UUID membership_id
        +UUID user_id
        +UUID restaurant_id
        +String vendor_role
    }

    class Cart {
        +UUID cart_id
        +UUID user_id
        +UUID restaurant_id
        +DateTime updated_at
    }

    class CartItem {
        +UUID cart_item_id
        +UUID cart_id
        +UUID item_id
        +Integer quantity
        +String special_instructions
    }

    class FoodOrder {
        +UUID order_id
        +String order_number
        +UUID user_id
        +UUID restaurant_id
        +String status
        +Decimal subtotal_amount
        +Decimal tax_amount
        +Decimal fee_amount
        +Decimal total_amount
        +String payment_method
        +String payment_status
        +String pickup_code
        +String pickup_verification_hash
        +String idempotency_key
        +DateTime created_at
    }

    class FoodOrderItem {
        +UUID order_item_id
        +UUID order_id
        +UUID item_id
        +String item_name_snapshot
        +Decimal unit_price_snapshot
        +Integer quantity
        +Decimal subtotal
    }

    class OrderStatusHistory {
        +UUID history_id
        +UUID order_id
        +String from_status
        +String to_status
        +UUID changed_by_user_id
        +String note
        +DateTime created_at
    }

    class RestaurantReview {
        +UUID review_id
        +UUID restaurant_id
        +UUID order_id
        +UUID user_id
        +Integer rating
        +String comment
        +DateTime created_at
    }

    class CartService {
        +get_or_create_cart(db, user_id) Cart
        +add_item_to_cart(db, user_id, item_id, quantity, notes) CartResponse
        +update_cart_item(db, user_id, cart_item_id, quantity) CartResponse
        +remove_cart_item(db, user_id, cart_item_id) CartResponse
        +clear_cart(db, user_id) CartResponse
        +calculate_cart_totals(items) Tuple
    }

    class OrderService {
        +generate_order_number(db) String
        +checkout_cart(db, user_id, idempotency_key, instructions) FoodOrder
        +get_order_by_id(db, order_id, user_id, role) FoodOrder
        +list_student_orders(db, user_id) List
        +update_order_status(db, order_id, target_status, user_id, role) FoodOrder
        +verify_and_complete_pickup(db, order_id, pickup_code, vendor_id, role) FoodOrder
        +submit_review(db, user_id, order_id, rating, comment) RestaurantReview
    }

    class RestaurantService {
        +list_restaurants(db, search, cuisine, dietary, category) List
        +get_restaurant_by_id_or_slug(db, identifier) Restaurant
        +get_restaurant_menu(db, restaurant_id) List
        +recalculate_restaurant_rating(db, restaurant_id) Void
    }

    class VendorService {
        +verify_vendor_access(db, user_id, restaurant_id, role) VendorMembership
        +get_vendor_restaurants(db, user_id, role) List
        +create_menu_item(db, restaurant_id, data, user_id, role) MenuItem
        +update_menu_item(db, item_id, data, user_id, role) MenuItem
        +list_restaurant_orders(db, restaurant_id, user_id, role, status) List
        +get_restaurant_sales_summary(db, restaurant_id, user_id, role) Dict
    }

    Restaurant "1" *-- "0..*" MenuCategory : organizes
    MenuCategory "1" *-- "0..*" MenuItem : contains
    Restaurant "1" *-- "0..*" RestaurantOperatingHours : defines
    Restaurant "1" *-- "0..*" VendorMembership : assigned_to
    Cart "1" *-- "0..*" CartItem : holds
    MenuItem "1" -- "0..*" CartItem : references
    FoodOrder "1" *-- "1..*" FoodOrderItem : contains
    FoodOrder "1" *-- "0..*" OrderStatusHistory : tracks
    FoodOrder "1" -- "0..1" RestaurantReview : qualifies
    CartService ..> Cart : manages
    OrderService ..> FoodOrder : manages
    RestaurantService ..> Restaurant : queries
    VendorService ..> MenuItem : manages
```

---

## 7. UML Activity Diagrams

### 7.1 Student Cart, Checkout & Order Creation Activity Diagram

```mermaid
flowchart TD
    Start([Student clicks 'Add to Cart']) --> CheckCart{Active Cart exists?}
    CheckCart -- No --> CreateCart[Create persistent Cart record in food_db]
    CheckCart -- Yes --> CheckRest{Item from same restaurant?}
    CreateCart --> CheckRest

    CheckRest -- No --> ConflictErr[Raise HTTP 409 Conflict\n'Cart contains items from another kitchen']
    ConflictErr --> ShowConflictModal[Frontend displays Conflict Modal:\nReplace Cart or Cancel]
    ShowConflictModal --> AbortAdd([Add to Cart Cancelled])

    CheckRest -- Yes --> CheckAvail{Restaurant active & item available?}
    CheckAvail -- No --> InactiveErr[Raise HTTP 400 Bad Request\n'Item currently unavailable']
    InactiveErr --> EndInactive([Item Not Added])

    CheckAvail -- Yes --> UpsertItem[Upsert CartItem in food_db\nSet quantity & special instructions]
    UpsertItem --> CalcTotals[Calculate exact Decimal billing totals:\nSubtotal + 5% GST + ₹5.00 Eco-Fee\nROUND_HALF_UP precision]
    CalcTotals --> ReturnCart[Return updated CartResponse to Frontend UI]

    ReturnCart --> ProceedCheckout{Student proceeds to Checkout?}
    ProceedCheckout -- No --> Browsing([Student continues browsing])

    ProceedCheckout -- Yes --> BeginTx[Begin ACID Database Transaction\nSessionLocal context]
    BeginTx --> CheckIdemp{idempotency_key already processed?}
    CheckIdemp -- Yes --> ReturnExisting[Return existing FoodOrder\nPrevents duplicate billing]
    ReturnExisting --> EndSuccess([Order Verified])

    CheckIdemp -- No --> CheckStock{All items in stock?\ninventory_count >= qty}
    CheckStock -- No --> StockErr[Rollback Transaction\nRaise HTTP 400 Out of Stock]
    StockErr --> EndOOS([Order Placement Failed])

    CheckStock -- Yes --> DecStock[Atomic inventory decrement:\nUPDATE menu_items WHERE inventory_count >= qty]
    DecStock --> SnapshotPrices[Freeze line-item unit prices & names\nInsert FoodOrderItem snapshots]
    SnapshotPrices --> GenPickupPIN[Generate 6-digit counter pickup code\nCompute HMAC-SHA256 hash with secret salt]
    GenPickupPIN --> InsertOrder[Insert FoodOrder:\nstatus='PLACED', payment_status='PENDING']
    InsertOrder --> InsertHistory[Insert initial OrderStatusHistory record]
    InsertHistory --> ClearCart[DELETE FROM cart_items WHERE cart_id = :id]
    ClearCart --> CommitTx[Commit ACID Transaction]
    CommitTx --> ReturnPass[Return Order Pass with 6-digit code to Student UI]
    ReturnPass --> EndOrderPlaced([Order Placed Successfully])
```

### 7.2 Vendor Order Processing, Pickup Verification & Settlement Activity Diagram

```mermaid
flowchart TD
    StartVendor([Vendor opens Live Kitchen Portal]) --> AuthVendor[Authenticate JWT & verify vendor_memberships]
    AuthVendor --> CheckVendorAccess{Authorized vendor for restaurant?}
    CheckVendorAccess -- No --> AccessDenied[Raise HTTP 403 Forbidden]
    AccessDenied --> EndAuthFail([Access Denied])

    CheckVendorAccess -- Yes --> FetchOrders[GET /api/v1/food/vendor/restaurants/:id/orders\nLoad incoming orders in PLACED state]
    FetchOrders --> ClickAccept[Vendor clicks 'Accept Order'\nPOST /api/v1/food/orders/:id/status]
    ClickAccept --> UpdateAccepted[Update status='ACCEPTED'\nAppend OrderStatusHistory log]
    UpdateAccepted --> ClickCook[Vendor clicks 'Start Cooking'\nPOST /api/v1/food/orders/:id/status]
    ClickCook --> UpdatePrep[Update status='PREPARING'\nAppend OrderStatusHistory log]
    UpdatePrep --> ClickReady[Vendor clicks 'Mark Ready'\nPOST /api/v1/food/orders/:id/status]
    ClickReady --> UpdateReady[Update status='READY_FOR_PICKUP'\nAppend OrderStatusHistory log]

    UpdateReady --> StudentArrives[Student arrives at kitchen counter\nDisplays 6-digit PIN on Order Pass]
    StudentArrives --> EnterPIN[Vendor enters 6-digit PIN in Counter Verification Modal\nPOST /api/v1/food/orders/:id/verify-pickup]
    EnterPIN --> HashCheck[Backend recomputes HMAC-SHA256 of entered PIN\nCompare against stored pickup_verification_hash]

    HashCheck --> IsHashValid{Hash matches stored hash?}
    IsHashValid -- No --> HashMismatch[Raise HTTP 400 Bad Request\n'Invalid pickup code. Meal handoff denied.']
    HashMismatch --> EndFraud([Handoff Blocked])

    IsHashValid -- Yes --> BeginSettleTx[Begin ACID Settlement Transaction]
    BeginSettleTx --> SettleOrder[Update FoodOrder.status = 'COMPLETED'\nUpdate FoodOrder.payment_status = 'PAID'\nRecord pickup_verified_at timestamp]
    SettleOrder --> SettleHistory[Append OrderStatusHistory: READY -> COMPLETED]
    SettleHistory --> CommitSettleTx[Commit ACID Transaction]
    CommitSettleTx --> HandoffFood[Hand over fresh hot meal to student]
    HandoffFood --> UnlockReview[Unlock Review Eligibility for Student\nOrder eligible only when status == 'COMPLETED']

    UnlockReview --> StudentReview{Student submits review?}
    StudentReview -- No --> OrderComplete([Order Lifecycle Finished])
    StudentReview -- Yes --> InsertReview[POST /api/v1/food/orders/:id/reviews\nInsert RestaurantReview\nRecalculate restaurant rating_average]
    InsertReview --> ReviewSaved([Review Verified & Saved])
```

---

## 8. Entity-Relationship (ER) Diagram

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

## 9. Deployment Architecture Diagram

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

            subgraph Food_DB_Container["food-postgres (PostgreSQL 16)"]
                DBFood[("food_db (Port 5433)\nVolume: food_postgres_data")]
            end

            subgraph Transit_Backend_Container["transportation-backend"]
                PyTransit["Python 3.11 + FastAPI (Port 8000)"]
            end

            subgraph Transit_DB_Container["transit-postgres (PostgreSQL 16)"]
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
