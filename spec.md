# Product Listing & Bidding System - Technical Specification

## 1. Project Overview

A full-stack e-commerce platform with fixed-price purchasing and auction/bidding capabilities. The system includes advanced referral tracking for influencers/affiliates, comprehensive admin controls, and real-time bidding functionality.

### Tech Stack
- **Backend**: Django 5.x + Django Rest Framework (DRF)
- **Frontend**: Vue 3 (Composition API) + Pinia + Vue Router
- **Database**: PostgreSQL 16
- **Cache/Queue**: Redis (for sessions, caching, Celery broker)
- **Task Queue**: Celery (for async tasks like bid closing)
- **Containerization**: Docker + Docker Compose
- **API Documentation**: drf-spectacular (OpenAPI 3.0)

---

## 2. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         NGINX (Reverse Proxy)                    │
│                    (Static files, SSL termination)               │
└─────────────────────┬───────────────────────┬───────────────────┘
                      │                       │
                      ▼                       ▼
┌─────────────────────────────┐   ┌─────────────────────────────┐
│     Vue 3 Frontend          │   │    Django DRF Backend       │
│     (Port 3000)             │   │    (Port 8000)              │
│  - Vite dev server          │   │  - REST API                 │
│  - Pinia state              │   │  - JWT Auth                 │
│  - Vue Router               │   │  - WebSocket (bidding)      │
└─────────────────────────────┘   └──────────────┬──────────────┘
                                                 │
                      ┌──────────────────────────┼──────────────────────────┐
                      │                          │                          │
                      ▼                          ▼                          ▼
            ┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
            │   PostgreSQL    │      │      Redis      │      │     Celery      │
            │   (Port 5432)   │      │   (Port 6379)   │      │    Workers      │
            │  - Main DB      │      │  - Cache        │      │  - Bid closing  │
            │  - Audit logs   │      │  - Sessions     │      │  - Notifications│
            └─────────────────┘      │  - Celery broker│      │  - Reports      │
                                     └─────────────────┘      └─────────────────┘
```

---

## 3. Database Schema

### 3.1 User Management

```sql
-- Custom User Model (extends AbstractUser)
users
├── id (UUID, PK)
├── email (unique, required)
├── password (hashed)
├── first_name
├── last_name
├── phone (optional)
├── role (enum: admin, customer)
├── is_active
├── is_blocked (for bidding block)
├── created_at
└── updated_at

-- User addresses
user_addresses
├── id (UUID, PK)
├── user_id (FK → users)
├── address_line_1
├── address_line_2
├── city
├── state
├── postal_code
├── country
├── is_default
├── created_at
└── updated_at
```

### 3.2 Category & Sub-Category

```sql
categories
├── id (UUID, PK)
├── name (unique)
├── slug (unique, auto-generated)
├── status (enum: active, inactive)
├── created_at
└── updated_at

sub_categories
├── id (UUID, PK)
├── category_id (FK → categories)
├── name
├── slug (unique)
├── status (enum: active, inactive)
├── created_at
└── updated_at

-- Constraints:
-- UNIQUE(category_id, name)
```

### 3.3 Products

```sql
products
├── id (UUID, PK)
├── sku (unique, admin-defined or auto)
├── name
├── slug (unique)
├── description (text)
├── category_id (FK → categories)
├── sub_category_id (FK → sub_categories)
├── price (decimal 10,2)
├── quantity (integer, default 0)
├── status (enum: active, inactive)
├── created_at
└── updated_at

product_images
├── id (UUID, PK)
├── product_id (FK → products)
├── image_url (file path)
├── is_primary (boolean)
├── sort_order (integer)
├── created_at
└── updated_at

-- Constraints:
-- Max 4 images per product
-- Exactly 1 primary image per product
```

### 3.4 Product Tags

```sql
tags
├── id (UUID, PK)
├── name (unique: sold_out, premium, referral_only, bidding_enabled)
├── is_system (boolean - true for sold_out)
├── created_at
└── updated_at

product_tags
├── id (UUID, PK)
├── product_id (FK → products)
├── tag_id (FK → tags)
├── created_at
└── updated_at

-- Constraints:
-- UNIQUE(product_id, tag_id)
```

### 3.5 Bidding System

```sql
bidding_configs
├── id (UUID, PK)
├── product_id (FK → products, unique)
├── minimum_bid_value (decimal 10,2)
├── bid_increment (decimal 10,2, default 1.00)
├── maximum_buy_value (decimal 10,2, nullable)
├── bidding_start_time (datetime)
├── bidding_end_time (datetime)
├── auto_close_on_max_value (boolean)
├── status (enum: scheduled, active, ended, cancelled)
├── winner_id (FK → users, nullable)
├── winning_bid_id (FK → bids, nullable)
├── created_at
└── updated_at

bids
├── id (UUID, PK)
├── bidding_config_id (FK → bidding_configs)
├── user_id (FK → users)
├── amount (decimal 10,2)
├── is_instant_buy (boolean)
├── status (enum: active, outbid, won, cancelled)
├── created_at
└── updated_at

-- Indexes:
-- (bidding_config_id, amount DESC) for highest bid queries
-- (user_id, created_at) for user bid history
```

### 3.6 Referral System

```sql
referral_persons
├── id (UUID, PK)
├── name
├── email (unique)
├── phone (optional)
├── type (enum: influencer, affiliate, marketing, sales_agent, other)
├── status (enum: active, inactive)
├── created_at
└── updated_at

referral_codes
├── id (UUID, PK)
├── code (unique, uppercase)
├── referral_person_id (FK → referral_persons)
├── discount_type (enum: percentage, fixed)
├── discount_value (decimal 10,2)
├── minimum_order_value (decimal 10,2, nullable)
├── expiry_date (date, nullable)
├── usage_limit (integer, nullable)
├── usage_count (integer, default 0)
├── status (enum: active, inactive)
├── created_at
└── updated_at

referral_usage
├── id (UUID, PK)
├── order_id (FK → orders)
├── referral_code_id (FK → referral_codes)
├── referral_person_id (FK → referral_persons)
├── customer_id (FK → users)
├── discount_given (decimal 10,2)
├── order_total (decimal 10,2)
├── created_at
└── updated_at
```

### 3.7 Orders

```sql
orders
├── id (UUID, PK)
├── order_number (unique, auto-generated)
├── user_id (FK → users)
├── status (enum: pending_payment, paid, processing, shipped, delivered, cancelled, refunded)
├── subtotal (decimal 10,2)
├── discount_amount (decimal 10,2, default 0)
├── total (decimal 10,2)
├── payment_deadline (datetime, nullable - for bidding wins)
├── shipping_address_id (FK → user_addresses)
├── notes (text, nullable)
├── created_at
└── updated_at

order_items
├── id (UUID, PK)
├── order_id (FK → orders)
├── product_id (FK → products)
├── quantity (integer)
├── unit_price (decimal 10,2)
├── is_bidding_item (boolean)
├── bid_id (FK → bids, nullable)
├── created_at
└── updated_at
```

### 3.8 Audit Logs

```sql
audit_logs
├── id (UUID, PK)
├── user_id (FK → users, nullable)
├── action (enum: create, update, delete, status_change, bid_placed, bid_cancelled, order_created, refund, admin_override)
├── entity_type (string: product, category, bid, order, referral, etc.)
├── entity_id (UUID)
├── old_values (JSONB, nullable)
├── new_values (JSONB, nullable)
├── ip_address
├── user_agent
├── created_at
└── updated_at

-- Indexes:
-- (entity_type, entity_id)
-- (user_id, created_at)
-- (action, created_at)
```

---

## 4. Backend Structure (Django DRF)

### 4.1 Project Structure

```
backend/
├── config/
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── development.py
│   │   └── production.py
│   ├── urls.py
│   ├── wsgi.py
│   ├── asgi.py
│   └── celery.py
├── apps/
│   ├── __init__.py
│   ├── users/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── permissions.py
│   │   ├── signals.py
│   │   └── tests/
│   ├── categories/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── tests/
│   ├── products/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── filters.py
│   │   ├── signals.py
│   │   └── tests/
│   ├── bidding/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── consumers.py      # WebSocket for real-time bids
│   │   ├── tasks.py          # Celery tasks
│   │   ├── signals.py
│   │   └── tests/
│   ├── referrals/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── middleware.py     # Referral code cookie handling
│   │   └── tests/
│   ├── orders/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── services.py       # Order creation logic
│   │   └── tests/
│   └── audit/
│       ├── __init__.py
│       ├── models.py
│       ├── mixins.py         # AuditableMixin for views
│       ├── signals.py
│       └── tests/
├── core/
│   ├── __init__.py
│   ├── models.py             # BaseModel with UUID, timestamps
│   ├── pagination.py
│   ├── exceptions.py
│   ├── permissions.py
│   └── utils.py
├── manage.py
├── requirements/
│   ├── base.txt
│   ├── development.txt
│   └── production.txt
└── pytest.ini
```

### 4.2 API Endpoints

#### Authentication
```
POST   /api/v1/auth/register/              # Customer registration
POST   /api/v1/auth/login/                 # JWT login
POST   /api/v1/auth/logout/                # Logout (blacklist token)
POST   /api/v1/auth/token/refresh/         # Refresh JWT token
POST   /api/v1/auth/password/reset/        # Request password reset
POST   /api/v1/auth/password/reset/confirm/# Confirm password reset
GET    /api/v1/auth/me/                    # Current user profile
PATCH  /api/v1/auth/me/                    # Update profile
```

#### Categories (Admin)
```
GET    /api/v1/categories/                 # List all categories
POST   /api/v1/categories/                 # Create category [Admin]
GET    /api/v1/categories/{id}/            # Get category detail
PATCH  /api/v1/categories/{id}/            # Update category [Admin]
DELETE /api/v1/categories/{id}/            # Delete category [Admin]
GET    /api/v1/categories/{id}/subcategories/  # List subcategories
```

#### Sub-Categories (Admin)
```
GET    /api/v1/subcategories/              # List all subcategories
POST   /api/v1/subcategories/              # Create subcategory [Admin]
GET    /api/v1/subcategories/{id}/         # Get subcategory detail
PATCH  /api/v1/subcategories/{id}/         # Update subcategory [Admin]
DELETE /api/v1/subcategories/{id}/         # Delete subcategory [Admin]
```

#### Products
```
GET    /api/v1/products/                   # List products (filtered)
POST   /api/v1/products/                   # Create product [Admin]
GET    /api/v1/products/{id}/              # Get product detail
PATCH  /api/v1/products/{id}/              # Update product [Admin]
DELETE /api/v1/products/{id}/              # Delete product [Admin]
POST   /api/v1/products/{id}/images/       # Upload image [Admin]
DELETE /api/v1/products/{id}/images/{img_id}/  # Delete image [Admin]
PATCH  /api/v1/products/{id}/images/{img_id}/  # Update image (set primary) [Admin]
PATCH  /api/v1/products/{id}/inventory/    # Update quantity [Admin]
GET    /api/v1/products/premium/           # List premium products
GET    /api/v1/products/bidding/           # List bidding products
```

#### Tags (Admin)
```
GET    /api/v1/tags/                       # List all tags
POST   /api/v1/products/{id}/tags/         # Add tag to product [Admin]
DELETE /api/v1/products/{id}/tags/{tag_id}/# Remove tag from product [Admin]
```

#### Bidding
```
GET    /api/v1/bidding/                    # List active bidding products
GET    /api/v1/bidding/{product_id}/       # Get bidding details
POST   /api/v1/bidding/{product_id}/bid/   # Place a bid [Customer]
POST   /api/v1/bidding/{product_id}/instant-buy/  # Instant buy [Customer]
GET    /api/v1/bidding/{product_id}/history/      # Bid history
GET    /api/v1/bidding/my-bids/            # User's bid history [Customer]

# Admin endpoints
POST   /api/v1/admin/bidding/              # Create bidding config [Admin]
PATCH  /api/v1/admin/bidding/{id}/         # Update bidding config [Admin]
POST   /api/v1/admin/bidding/{id}/end/     # End bidding early [Admin]
POST   /api/v1/admin/bidding/{id}/cancel/  # Cancel bidding [Admin]
DELETE /api/v1/admin/bids/{bid_id}/        # Cancel specific bid [Admin]
```

#### Referrals
```
GET    /api/v1/referral/validate/{code}/   # Validate referral code
POST   /api/v1/referral/apply/             # Apply referral code to session

# Admin endpoints
GET    /api/v1/admin/referral-persons/     # List referral persons [Admin]
POST   /api/v1/admin/referral-persons/     # Create referral person [Admin]
GET    /api/v1/admin/referral-persons/{id}/# Get referral person [Admin]
PATCH  /api/v1/admin/referral-persons/{id}/# Update referral person [Admin]
GET    /api/v1/admin/referral-persons/{id}/stats/  # Get person stats [Admin]

GET    /api/v1/admin/referral-codes/       # List referral codes [Admin]
POST   /api/v1/admin/referral-codes/       # Create referral code [Admin]
GET    /api/v1/admin/referral-codes/{id}/  # Get referral code [Admin]
PATCH  /api/v1/admin/referral-codes/{id}/  # Update referral code [Admin]
GET    /api/v1/admin/referral-codes/{id}/usage/    # Get code usage [Admin]
```

#### Orders
```
GET    /api/v1/orders/                     # List user's orders [Customer]
POST   /api/v1/orders/                     # Create order [Customer]
GET    /api/v1/orders/{id}/                # Get order detail
POST   /api/v1/orders/{id}/pay/            # Process payment [Customer]

# Admin endpoints
GET    /api/v1/admin/orders/               # List all orders [Admin]
PATCH  /api/v1/admin/orders/{id}/status/   # Update order status [Admin]
POST   /api/v1/admin/orders/{id}/refund/   # Refund order [Admin]
```

#### User Management (Admin)
```
GET    /api/v1/admin/users/                # List all users [Admin]
GET    /api/v1/admin/users/{id}/           # Get user detail [Admin]
PATCH  /api/v1/admin/users/{id}/           # Update user [Admin]
POST   /api/v1/admin/users/{id}/block/     # Block user from bidding [Admin]
POST   /api/v1/admin/users/{id}/unblock/   # Unblock user [Admin]
```

#### Audit Logs (Admin)
```
GET    /api/v1/admin/audit-logs/           # List audit logs [Admin]
GET    /api/v1/admin/audit-logs/{entity_type}/{entity_id}/  # Entity history [Admin]
```

#### Reports (Admin)
```
GET    /api/v1/admin/reports/sales/        # Sales report [Admin]
GET    /api/v1/admin/reports/referrals/    # Referral performance [Admin]
GET    /api/v1/admin/reports/bidding/      # Bidding analytics [Admin]
GET    /api/v1/admin/reports/export/       # Export reports (CSV/Excel) [Admin]
```

---

## 5. Frontend Structure (Vue 3)

### 5.1 Project Structure

```
frontend/
├── public/
│   └── favicon.ico
├── src/
│   ├── assets/
│   │   ├── styles/
│   │   │   ├── main.scss
│   │   │   ├── variables.scss
│   │   │   └── components/
│   │   └── images/
│   ├── components/
│   │   ├── common/
│   │   │   ├── AppHeader.vue
│   │   │   ├── AppFooter.vue
│   │   │   ├── AppSidebar.vue
│   │   │   ├── LoadingSpinner.vue
│   │   │   ├── Pagination.vue
│   │   │   ├── Modal.vue
│   │   │   ├── Toast.vue
│   │   │   └── ConfirmDialog.vue
│   │   ├── products/
│   │   │   ├── ProductCard.vue
│   │   │   ├── ProductGrid.vue
│   │   │   ├── ProductFilters.vue
│   │   │   ├── ProductImages.vue
│   │   │   ├── ProductTags.vue
│   │   │   └── ProductQuantitySelector.vue
│   │   ├── bidding/
│   │   │   ├── BiddingCard.vue
│   │   │   ├── BiddingTimer.vue
│   │   │   ├── BidForm.vue
│   │   │   ├── BidHistory.vue
│   │   │   ├── CurrentBidDisplay.vue
│   │   │   └── InstantBuyButton.vue
│   │   ├── cart/
│   │   │   ├── CartItem.vue
│   │   │   ├── CartSummary.vue
│   │   │   └── ReferralCodeInput.vue
│   │   ├── orders/
│   │   │   ├── OrderCard.vue
│   │   │   ├── OrderTimeline.vue
│   │   │   └── OrderItems.vue
│   │   └── admin/
│   │       ├── DataTable.vue
│   │       ├── StatsCard.vue
│   │       ├── ChartWidget.vue
│   │       ├── ImageUploader.vue
│   │       └── FormBuilder.vue
│   ├── composables/
│   │   ├── useAuth.js
│   │   ├── useProducts.js
│   │   ├── useBidding.js
│   │   ├── useCart.js
│   │   ├── useOrders.js
│   │   ├── useReferral.js
│   │   ├── useWebSocket.js
│   │   ├── useToast.js
│   │   └── usePagination.js
│   ├── layouts/
│   │   ├── DefaultLayout.vue
│   │   ├── AdminLayout.vue
│   │   └── AuthLayout.vue
│   ├── pages/
│   │   ├── public/
│   │   │   ├── HomePage.vue
│   │   │   ├── ProductsPage.vue
│   │   │   ├── ProductDetailPage.vue
│   │   │   ├── BiddingPage.vue
│   │   │   ├── BiddingDetailPage.vue
│   │   │   ├── PremiumProductsPage.vue
│   │   │   ├── CartPage.vue
│   │   │   ├── CheckoutPage.vue
│   │   │   └── ReferralLandingPage.vue
│   │   ├── auth/
│   │   │   ├── LoginPage.vue
│   │   │   ├── RegisterPage.vue
│   │   │   ├── ForgotPasswordPage.vue
│   │   │   └── ResetPasswordPage.vue
│   │   ├── customer/
│   │   │   ├── ProfilePage.vue
│   │   │   ├── OrdersPage.vue
│   │   │   ├── OrderDetailPage.vue
│   │   │   ├── MyBidsPage.vue
│   │   │   └── AddressesPage.vue
│   │   └── admin/
│   │       ├── DashboardPage.vue
│   │       ├── categories/
│   │       │   ├── CategoriesListPage.vue
│   │       │   └── CategoryFormPage.vue
│   │       ├── products/
│   │       │   ├── ProductsListPage.vue
│   │       │   └── ProductFormPage.vue
│   │       ├── bidding/
│   │       │   ├── BiddingListPage.vue
│   │       │   ├── BiddingFormPage.vue
│   │       │   └── BiddingManagePage.vue
│   │       ├── referrals/
│   │       │   ├── ReferralPersonsPage.vue
│   │       │   ├── ReferralCodesPage.vue
│   │       │   └── ReferralReportsPage.vue
│   │       ├── orders/
│   │       │   ├── OrdersListPage.vue
│   │       │   └── OrderManagePage.vue
│   │       ├── users/
│   │       │   ├── UsersListPage.vue
│   │       │   └── UserDetailPage.vue
│   │       ├── reports/
│   │       │   └── ReportsPage.vue
│   │       └── audit/
│   │           └── AuditLogsPage.vue
│   ├── router/
│   │   ├── index.js
│   │   ├── guards.js
│   │   └── routes/
│   │       ├── public.js
│   │       ├── auth.js
│   │       ├── customer.js
│   │       └── admin.js
│   ├── services/
│   │   ├── api.js              # Axios instance
│   │   ├── auth.service.js
│   │   ├── products.service.js
│   │   ├── categories.service.js
│   │   ├── bidding.service.js
│   │   ├── orders.service.js
│   │   ├── referral.service.js
│   │   ├── users.service.js
│   │   └── reports.service.js
│   ├── stores/
│   │   ├── index.js
│   │   ├── auth.store.js
│   │   ├── cart.store.js
│   │   ├── products.store.js
│   │   ├── bidding.store.js
│   │   └── ui.store.js
│   ├── utils/
│   │   ├── constants.js
│   │   ├── formatters.js
│   │   ├── validators.js
│   │   └── helpers.js
│   ├── App.vue
│   └── main.js
├── .env.example
├── .env.development
├── .env.production
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
└── postcss.config.js
```

### 5.2 Key Frontend Features

#### Real-time Bidding
- WebSocket connection for live bid updates
- Countdown timer component with auto-refresh
- Optimistic UI updates with rollback on failure

#### Referral System
- Cookie-based referral code storage (30-day validity)
- Auto-apply referral from URL parameter (`?ref=CODE`)
- Discount preview at checkout

#### State Management (Pinia Stores)
- `auth.store.js`: User authentication, JWT tokens
- `cart.store.js`: Shopping cart, referral discount
- `products.store.js`: Product listing, filters
- `bidding.store.js`: Active bids, WebSocket state
- `ui.store.js`: Toast notifications, modals, loading states

---

## 6. Authentication & Authorization

### 6.1 JWT Configuration
```python
# Django Simple JWT settings
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
}
```

### 6.2 Permission Classes
```python
# Custom permissions
class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'admin'

class IsCustomer(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'customer'

class IsNotBlockedForBidding(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and not request.user.is_blocked
```

---

## 7. Celery Tasks

### 7.1 Bidding Tasks
```python
# apps/bidding/tasks.py

@shared_task
def close_ended_biddings():
    """Run every minute to close biddings that have reached end time."""
    pass

@shared_task
def notify_bidding_winner(bidding_config_id):
    """Send notification to winning bidder."""
    pass

@shared_task
def notify_outbid(bid_id, new_bid_id):
    """Notify user they've been outbid."""
    pass

@shared_task
def check_payment_deadline():
    """Check and handle expired payment deadlines."""
    pass
```

### 7.2 Scheduled Tasks (Celery Beat)
```python
CELERY_BEAT_SCHEDULE = {
    'close-ended-biddings': {
        'task': 'apps.bidding.tasks.close_ended_biddings',
        'schedule': 60.0,  # Every minute
    },
    'check-payment-deadlines': {
        'task': 'apps.bidding.tasks.check_payment_deadline',
        'schedule': 300.0,  # Every 5 minutes
    },
    'cleanup-expired-referrals': {
        'task': 'apps.referrals.tasks.cleanup_expired_codes',
        'schedule': crontab(hour=0, minute=0),  # Daily at midnight
    },
}
```

---

## 8. WebSocket Implementation

### 8.1 Django Channels Consumer
```python
# apps/bidding/consumers.py

class BiddingConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.product_id = self.scope['url_route']['kwargs']['product_id']
        self.room_group_name = f'bidding_{self.product_id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def bid_update(self, event):
        """Send bid update to WebSocket clients."""
        await self.send_json({
            'type': 'bid_update',
            'data': event['data']
        })

    async def bidding_ended(self, event):
        """Notify clients that bidding has ended."""
        await self.send_json({
            'type': 'bidding_ended',
            'data': event['data']
        })
```

---

## 9. Docker Configuration

### 9.1 Directory Structure
```
project-root/
├── docker/
│   ├── backend/
│   │   ├── Dockerfile
│   │   └── entrypoint.sh
│   ├── frontend/
│   │   ├── Dockerfile
│   │   └── nginx.conf
│   └── nginx/
│       ├── Dockerfile
│       └── nginx.conf
├── docker-compose.yml
├── docker-compose.override.yml  # Development overrides
├── docker-compose.prod.yml      # Production config
├── .env.example
└── .dockerignore
```

### 9.2 docker-compose.yml
```yaml
version: '3.9'

services:
  db:
    image: postgres:16-alpine
    container_name: shoes_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER} -d ${DB_NAME}"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: shoes_redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: ./backend
      dockerfile: ../docker/backend/Dockerfile
    container_name: shoes_backend
    command: python manage.py runserver 0.0.0.0:8000
    volumes:
      - ./backend:/app
      - static_volume:/app/staticfiles
      - media_volume:/app/media
    ports:
      - "8000:8000"
    environment:
      - DEBUG=1
      - DATABASE_URL=postgres://${DB_USER}:${DB_PASSWORD}@db:5432/${DB_NAME}
      - REDIS_URL=redis://redis:6379/0
      - CELERY_BROKER_URL=redis://redis:6379/1
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy

  celery:
    build:
      context: ./backend
      dockerfile: ../docker/backend/Dockerfile
    container_name: shoes_celery
    command: celery -A config worker -l info
    volumes:
      - ./backend:/app
    environment:
      - DATABASE_URL=postgres://${DB_USER}:${DB_PASSWORD}@db:5432/${DB_NAME}
      - REDIS_URL=redis://redis:6379/0
      - CELERY_BROKER_URL=redis://redis:6379/1
    depends_on:
      - backend
      - redis

  celery-beat:
    build:
      context: ./backend
      dockerfile: ../docker/backend/Dockerfile
    container_name: shoes_celery_beat
    command: celery -A config beat -l info
    volumes:
      - ./backend:/app
    environment:
      - DATABASE_URL=postgres://${DB_USER}:${DB_PASSWORD}@db:5432/${DB_NAME}
      - CELERY_BROKER_URL=redis://redis:6379/1
    depends_on:
      - backend
      - redis

  frontend:
    build:
      context: ./frontend
      dockerfile: ../docker/frontend/Dockerfile
      target: development
    container_name: shoes_frontend
    volumes:
      - ./frontend:/app
      - /app/node_modules
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://localhost:8000/api/v1
      - VITE_WS_URL=ws://localhost:8000/ws
    depends_on:
      - backend

  nginx:
    build:
      context: ./docker/nginx
      dockerfile: Dockerfile
    container_name: shoes_nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - static_volume:/app/staticfiles
      - media_volume:/app/media
    depends_on:
      - backend
      - frontend

volumes:
  postgres_data:
  redis_data:
  static_volume:
  media_volume:
```

### 9.3 Backend Dockerfile
```dockerfile
# docker/backend/Dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements/base.txt requirements/development.txt ./requirements/
RUN pip install --upgrade pip && \
    pip install -r requirements/development.txt

COPY . .

# Copy and set entrypoint
COPY ../docker/backend/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
```

### 9.4 Frontend Dockerfile
```dockerfile
# docker/frontend/Dockerfile
FROM node:20-alpine AS development

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

EXPOSE 3000
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

# Production build
FROM node:20-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine AS production

COPY --from=build /app/dist /usr/share/nginx/html
COPY ../docker/frontend/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

---

## 10. Development Phases

### Phase 1: Foundation (Core Setup)
1. Initialize Django project with custom user model
2. Initialize Vue 3 project with Vite
3. Set up Docker Compose for development
4. Configure PostgreSQL and Redis
5. Set up JWT authentication
6. Create base models and migrations
7. Configure CORS and API versioning

### Phase 2: Category & Product Management
1. Implement Category CRUD (backend + frontend admin)
2. Implement Sub-Category CRUD
3. Implement Product CRUD with image upload
4. Implement product filtering and search
5. Implement tag system
6. Build product listing pages (customer-facing)
7. Build product detail page

### Phase 3: Bidding System
1. Implement bidding configuration model
2. Create bid placement API
3. Set up Django Channels for WebSocket
4. Implement real-time bid updates
5. Create Celery tasks for bid closing
6. Build bidding pages (listing + detail)
7. Implement instant-buy functionality
8. Build admin bidding management

### Phase 4: Referral System
1. Implement referral person management
2. Implement referral code CRUD
3. Create referral validation API
4. Implement cookie-based referral tracking
5. Integrate referral discount at checkout
6. Build referral analytics dashboard
7. Implement referral landing pages

### Phase 5: Order Management
1. Implement cart functionality (frontend store)
2. Create order placement API
3. Implement order status workflow
4. Build checkout flow
5. Integrate bidding wins into orders
6. Build customer order history
7. Build admin order management

### Phase 6: Admin Dashboard & Reports
1. Build admin dashboard with stats
2. Implement audit logging
3. Create sales reports
4. Create referral performance reports
5. Implement data export (CSV/Excel)
6. Build user management interface

### Phase 7: Polish & Production
1. Add comprehensive error handling
2. Implement loading states and skeletons
3. Add toast notifications
4. Optimize database queries (N+1, indexes)
5. Add API rate limiting
6. Security audit (OWASP checks)
7. Create production Docker configuration
8. Write deployment documentation

---

## 11. Environment Variables

### Backend (.env)
```env
# Django
DEBUG=1
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=shoes_db
DB_USER=shoes_user
DB_PASSWORD=secure_password
DB_HOST=db
DB_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/1

# JWT
JWT_SECRET_KEY=your-jwt-secret

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000

# File Storage
MEDIA_URL=/media/
MAX_IMAGE_SIZE_MB=5
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_WS_URL=ws://localhost:8000/ws
VITE_REFERRAL_COOKIE_DAYS=30
```

---

## 12. Testing Strategy

### Backend Testing
- **Unit Tests**: Models, serializers, services
- **Integration Tests**: API endpoints with test database
- **Coverage Target**: 80%+
- **Tools**: pytest, pytest-django, factory_boy, coverage

### Frontend Testing
- **Unit Tests**: Composables, utilities, stores
- **Component Tests**: Vue components with Vitest
- **E2E Tests**: Critical flows with Playwright
- **Coverage Target**: 70%+

### Key Test Scenarios
1. User registration and authentication flow
2. Product CRUD operations (admin)
3. Bid placement and validation
4. Bidding closing and winner determination
5. Referral code application and discount calculation
6. Order creation from cart and bidding wins
7. Inventory reduction on purchase
8. Concurrent bid handling

---

## 13. Security Considerations

1. **Input Validation**: All inputs validated at serializer level
2. **SQL Injection**: ORM usage, parameterized queries
3. **XSS Prevention**: Vue's default escaping, DRF response sanitization
4. **CSRF Protection**: JWT-based auth (stateless)
5. **Rate Limiting**: django-ratelimit on sensitive endpoints
6. **File Upload**: Validate file types, size limits, virus scanning
7. **Secrets Management**: Environment variables, never in code
8. **HTTPS**: Enforced in production via nginx
9. **Password Hashing**: Django's PBKDF2 (default)
10. **Audit Logging**: All sensitive operations logged

---

## 14. Monitoring & Logging

### Logging Configuration
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'logs/django.log',
            'formatter': 'verbose',
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {'handlers': ['file', 'console'], 'level': 'INFO'},
        'apps': {'handlers': ['file', 'console'], 'level': 'DEBUG'},
    },
}
```

### Production Monitoring (Recommendations)
- **APM**: Sentry for error tracking
- **Metrics**: Prometheus + Grafana
- **Log Aggregation**: ELK Stack or Loki

---

## 15. API Documentation

Auto-generated using drf-spectacular:
- **Swagger UI**: `/api/docs/`
- **ReDoc**: `/api/redoc/`
- **OpenAPI Schema**: `/api/schema/`

---

## 16. Commands Reference

### Development
```bash
# Start all services
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Run backend tests
docker-compose exec backend pytest

# Run frontend tests
docker-compose exec frontend npm run test

# View logs
docker-compose logs -f backend
```

### Production
```bash
# Build and start production
docker-compose -f docker-compose.prod.yml up -d --build

# Collect static files
docker-compose -f docker-compose.prod.yml exec backend python manage.py collectstatic --noinput
```

---

This specification provides a complete blueprint for implementing the Product Listing & Bidding System. Each phase builds upon the previous one, ensuring a logical development progression.
