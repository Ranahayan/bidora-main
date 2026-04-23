# Bidora - Technology Stack Deep Dive

## Table of Contents
1. [Backend Technologies](#backend-technologies)
2. [Frontend Technologies](#frontend-technologies)
3. [Database & Storage](#database--storage)
4. [Background Processing](#background-processing)
5. [Real-time Communication](#real-time-communication)
6. [Security](#security)
7. [Removing Optional Dependencies](#removing-optional-dependencies)

---

## Backend Technologies

### Django 5.0+ (Web Framework)

**What it does:**
- Handles HTTP requests/responses
- Provides ORM for database operations
- Built-in admin panel
- User authentication system
- Security middleware (CSRF, XSS protection)

**Why Django over alternatives:**

| Framework | Pros | Cons | Best For |
|-----------|------|------|----------|
| **Django** | Batteries-included, ORM, Admin | Monolithic, opinionated | Full-featured apps |
| Flask | Lightweight, flexible | Manual setup for everything | Microservices, APIs |
| FastAPI | Async, fast, modern | Newer ecosystem | High-performance APIs |
| Express.js | JavaScript everywhere | Callback complexity | Node.js teams |

**Our Choice:** Django - because we need admin panel, ORM, and rapid development.

---

### Django REST Framework (API Layer)

**What it does:**
- Serializes Django models to JSON
- Provides ViewSets for CRUD operations
- Authentication (JWT, Session, Token)
- Pagination, filtering, throttling
- API documentation (via drf-spectacular)

**Key Features Used:**
```python
# Serializers - Convert models to JSON
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'price']

# ViewSets - CRUD endpoints automatically
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

# Filtering
filter_backends = [DjangoFilterBackend, SearchFilter]
filterset_fields = ['category', 'status']
search_fields = ['name', 'description']
```

---

### Authentication (JWT with HTTP-Only Cookies)

**How it works:**
```
1. User logs in with email/password
2. Server validates credentials
3. Server generates JWT tokens (access + refresh)
4. Tokens stored in HTTP-Only cookies (not localStorage)
5. Browser auto-sends cookies with every request
6. Server validates JWT on each request
```

**Why HTTP-Only Cookies over localStorage:**

| Storage | XSS Vulnerable | CSRF Vulnerable | Recommendation |
|---------|---------------|-----------------|----------------|
| localStorage | ✅ Yes | ❌ No | ❌ Avoid for tokens |
| HTTP-Only Cookie | ❌ No | ✅ Yes (mitigated) | ✅ Recommended |

**Configuration:**
```python
# settings/base.py
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
}

JWT_COOKIE_HTTPONLY = True  # Cannot be accessed by JavaScript
JWT_COOKIE_SECURE = True    # HTTPS only in production
JWT_COOKIE_SAMESITE = 'Lax' # CSRF protection
```

---

## Frontend Technologies

### Nuxt.js 3.8+ (Vue Framework)

**What it does:**
- Server-Side Rendering (SSR) for SEO
- File-based routing (`pages/products/[id].vue`)
- Auto-imports (components, composables)
- Built-in state management support

**Why Nuxt over alternatives:**

| Framework | Rendering | SEO | Learning Curve |
|-----------|-----------|-----|----------------|
| **Nuxt.js** | SSR/SSG/SPA | Excellent | Moderate |
| Next.js | SSR/SSG/SPA | Excellent | Moderate |
| Create React App | SPA only | Poor | Easy |
| Vue CLI | SPA only | Poor | Easy |

**Our Choice:** Nuxt.js - SSR for SEO + Vue's simplicity.

---

### Pinia (State Management)

**What it does:**
- Centralized state for the app
- Type-safe with TypeScript
- DevTools integration
- Modular stores

**Store Example:**
```typescript
// stores/auth.ts
export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const isAuthenticated = computed(() => !!user.value)

  async function login(email: string, password: string) {
    const data = await $api('/auth/login/', { method: 'POST', body: { email, password } })
    user.value = data.user
  }

  return { user, isAuthenticated, login }
})
```

**Why Pinia over Vuex:**
- Simpler API (no mutations)
- TypeScript support out of the box
- Modular by default
- Smaller bundle size

---

### Tailwind CSS (Styling)

**What it does:**
- Utility-first CSS framework
- No custom CSS needed for most cases
- Consistent design system
- Purges unused CSS in production

**Example:**
```html
<!-- Traditional CSS -->
<button class="submit-button">Submit</button>
<style>
.submit-button {
  background-color: blue;
  color: white;
  padding: 8px 16px;
  border-radius: 4px;
}
</style>

<!-- Tailwind CSS -->
<button class="bg-blue-600 text-white px-4 py-2 rounded">Submit</button>
```

---

## Database & Storage

### PostgreSQL (Primary Database)

**What it does:**
- Stores all application data
- ACID transactions for data integrity
- JSON fields for flexible data
- Full-text search capabilities

**Why PostgreSQL over alternatives:**

| Database | Pros | Cons | Best For |
|----------|------|------|----------|
| **PostgreSQL** | Feature-rich, JSON, reliable | Heavier than MySQL | Complex apps |
| MySQL | Fast reads, widely used | Fewer features | Simple apps |
| MongoDB | Flexible schema | No ACID, complex queries | Document storage |
| SQLite | Zero config, embedded | No concurrent writes | Development, mobile |

**Key PostgreSQL Features Used:**
```python
# JSON field for flexible metadata
metadata = models.JSONField(default=dict)

# Array field for tags
tags = ArrayField(models.CharField(max_length=50))

# Full-text search
Product.objects.filter(name__search='shoes')
```

---

### Redis (Cache & Broker)

**What it does:**
1. **Caching** - Store frequently accessed data in memory
2. **Session storage** - User sessions across multiple servers
3. **Celery broker** - Message queue for background tasks
4. **Channel layer** - WebSocket message routing

**When Redis is essential:**
- Multiple backend instances (need shared cache/sessions)
- Background tasks with Celery
- Real-time features with WebSockets
- High-frequency data (bid counts, online users)

**When Redis is NOT needed:**
- Single server deployment
- No background tasks
- No real-time features
- Low traffic (< 500 concurrent users)

**Alternative without Redis:**
```python
# Use Django's database cache instead
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'cache_table',
    }
}
```

---

## Background Processing

### Celery (Task Queue)

**What it does:**
- Executes tasks asynchronously (non-blocking)
- Schedules periodic tasks (like cron)
- Distributes work across multiple workers

**Current Tasks in Bidora:**

| Task | Schedule | Purpose | Critical? |
|------|----------|---------|-----------|
| `close_ended_biddings` | Every 1 min | Auto-close expired auctions | ⚠️ Important |
| `activate_scheduled_biddings` | On trigger | Start scheduled auctions | ⚠️ Important |
| `check_payment_deadline` | Every 5 min | Cancel unpaid orders | Low |
| `cleanup_expired_codes` | Daily | Remove old referral codes | Low |
| `notify_bidding_winner` | On trigger | Email winner | Low |

**Celery Alternatives:**

| Alternative | Complexity | Best For |
|-------------|------------|----------|
| **Cron jobs** | Simple | Scheduled tasks, small scale |
| **Django-Q** | Medium | Django-integrated, simpler than Celery |
| **Huey** | Simple | Lightweight, Redis-backed |
| **APScheduler** | Simple | In-process scheduling |
| **RQ (Redis Queue)** | Simple | Simple task queue |

---

## Real-time Communication

### Django Channels (WebSockets)

**What it does:**
- Enables WebSocket connections
- Real-time bidirectional communication
- Used for live bid updates

**Current WebSocket Use Cases:**
1. Live bid updates (when someone places a bid)
2. Auction countdown synchronization
3. Real-time notifications

**When WebSockets are needed:**
- Live auctions with many concurrent bidders
- Chat features
- Real-time dashboards
- Collaborative features

**When WebSockets are NOT needed:**
- Low bid frequency
- Acceptable 3-5 second delay
- Simple notification needs (use email instead)

**Polling Alternative:**
```javascript
// Poll every 3 seconds instead of WebSocket
const pollBidding = async () => {
  const data = await fetch(`/api/bidding/${id}/`)
  updateUI(data)
}
setInterval(pollBidding, 3000)
```

---

## Security

### Security Features Implemented

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| JWT in HTTP-Only Cookies | `JWT_COOKIE_HTTPONLY = True` | Prevent XSS token theft |
| CSRF Protection | Django middleware | Prevent cross-site requests |
| Password Hashing | Django's PBKDF2 | Secure password storage |
| CORS | django-cors-headers | Control API access |
| SQL Injection | Django ORM | Parameterized queries |
| XSS Protection | Django templates | Auto-escaping |

---

## Removing Optional Dependencies

### Running Without Redis

**Step 1:** Update cache settings
```python
# settings/base.py
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'cache_table',
    }
}
```

**Step 2:** Run migration
```bash
python manage.py createcachetable
```

**Step 3:** Remove Channels (if not using WebSockets)
```python
# Remove from INSTALLED_APPS
# 'channels',

# Remove CHANNEL_LAYERS configuration
```

---

### Running Without Celery

**Step 1:** Remove Celery from requirements
```
# Remove from requirements/base.txt:
# celery>=5.3,<6.0
# redis>=5.0,<6.0
# django-celery-beat>=2.5,<3.0
```

**Step 2:** Remove from INSTALLED_APPS
```python
# Remove: 'django_celery_beat',
```

**Step 3:** Create management commands for tasks
```python
# apps/bidding/management/commands/close_biddings.py
from django.core.management.base import BaseCommand
from apps.bidding.tasks import close_ended_biddings

class Command(BaseCommand):
    def handle(self, *args, **options):
        close_ended_biddings()
```

**Step 4:** Set up cron job
```bash
# crontab -e
* * * * * cd /app && python manage.py close_biddings
*/5 * * * * cd /app && python manage.py check_payment_deadline
0 0 * * * cd /app && python manage.py cleanup_referrals
```

---

### Running Without WebSockets

**Step 1:** Remove Channels
```python
# Remove from INSTALLED_APPS: 'channels',
# Remove CHANNEL_LAYERS configuration
# Remove ASGI_APPLICATION
```

**Step 2:** Implement polling in frontend
```javascript
// composables/useBiddingPolling.ts
export function useBiddingPolling(biddingId: string) {
  const bidding = ref(null)

  const poll = async () => {
    bidding.value = await $api(`/bidding/${biddingId}/`)
  }

  onMounted(() => {
    poll()
    const interval = setInterval(poll, 3000) // Poll every 3 seconds
    onUnmounted(() => clearInterval(interval))
  })

  return { bidding }
}
```

---

### Minimal Production Setup (No Redis, No Celery, No WebSockets)

```python
# settings/production_minimal.py

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Third party (minimal)
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'django_filters',
    # Local apps
    'apps.users',
    'apps.categories',
    'apps.products',
    'apps.bidding',
    'apps.lottery',
    'apps.orders',
    'apps.payments',
    'apps.referrals',
    'apps.affiliates',
    'apps.audit',
]

# Use database cache
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'cache_table',
    }
}

# No Celery configuration needed
# No Channel Layers configuration needed
```

**Deployment:**
- Frontend: Vercel (free)
- Backend: Render / Railway (free tier)
- Database: Neon / Supabase (free tier)
- Cron: GitHub Actions (free) or Render Cron

---

## Summary

| Component | Required For | Can Skip If |
|-----------|--------------|-------------|
| Django | All functionality | Never |
| PostgreSQL | All functionality | Never |
| Redis | Celery, WebSockets, Caching | < 1000 users, no real-time |
| Celery | Background tasks | Manual operations OK |
| WebSockets | Live updates | 3-5 sec delay acceptable |
| Nuxt SSR | SEO | SPA is acceptable |

---

*Last Updated: February 2025*
