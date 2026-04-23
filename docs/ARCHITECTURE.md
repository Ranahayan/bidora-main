# Bidora - Architecture Documentation

## Table of Contents
1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [Technology Stack](#technology-stack)
4. [Application Modules](#application-modules)
5. [Scalability Guide](#scalability-guide)
6. [Deployment Options](#deployment-options)
7. [Infrastructure Decision Matrix](#infrastructure-decision-matrix)

---

## Overview

**Bidora** is a full-stack e-commerce platform specializing in product listings, live bidding auctions, and lottery systems. The platform supports multiple revenue models including direct sales, auction-based sales, and lottery-based product giveaways.

### Key Features
- Product catalog with categories and search
- Real-time bidding system with live updates
- Lottery system with ticket-based entries
- Wallet system for internal transactions
- Affiliate/Influencer program
- Referral code system with discounts
- Admin dashboard for complete management

---

## System Architecture

### High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENTS                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │   Browser    │  │  Mobile App  │  │   Admin      │  │   API        │    │
│  │   (Nuxt.js)  │  │   (Future)   │  │   Panel      │  │   Consumer   │    │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘    │
└─────────┼─────────────────┼─────────────────┼─────────────────┼─────────────┘
          │                 │                 │                 │
          └─────────────────┴────────┬────────┴─────────────────┘
                                     │
                              ┌──────▼──────┐
                              │   Nginx /   │
                              │   Vercel    │
                              │   (Proxy)   │
                              └──────┬──────┘
                                     │
          ┌──────────────────────────┼──────────────────────────┐
          │                          │                          │
    ┌─────▼─────┐             ┌──────▼──────┐            ┌──────▼──────┐
    │  Frontend │             │   Backend   │            │  WebSocket  │
    │  Nuxt.js  │             │   Django    │            │  Channels   │
    │   SSR     │             │   REST API  │            │  (Optional) │
    └───────────┘             └──────┬──────┘            └──────┬──────┘
                                     │                          │
                    ┌────────────────┼────────────────┐         │
                    │                │                │         │
             ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼─────────▼──────┐
             │ PostgreSQL  │  │   Celery    │  │        Redis          │
             │  Database   │  │   Worker    │  │  (Cache + Broker +    │
             │             │  │   + Beat    │  │   Channel Layer)      │
             └─────────────┘  └─────────────┘  └───────────────────────┘
```

### Request Flow

```
User Request → Nginx/CDN → Frontend (Nuxt SSR) → Backend API (Django)
                                                        │
                                                        ├── Database (PostgreSQL)
                                                        ├── Cache (Redis)
                                                        └── Background Tasks (Celery)
```

---

## Technology Stack

### Backend

| Technology | Version | Purpose | Why We Chose It |
|------------|---------|---------|-----------------|
| **Python** | 3.10+ | Runtime | Clean syntax, rich ecosystem, excellent for web development |
| **Django** | 5.0+ | Web Framework | Batteries-included, ORM, admin panel, security features |
| **Django REST Framework** | 3.14+ | API Layer | Industry standard for Django APIs, serialization, viewsets |
| **PostgreSQL** | 15+ | Database | ACID compliance, JSON support, full-text search, scalability |
| **Redis** | 7+ | Cache/Broker | In-memory speed, pub/sub, Celery broker, session store |
| **Celery** | 5.3+ | Task Queue | Async tasks, scheduled jobs, distributed processing |
| **Django Channels** | 4.0+ | WebSockets | Real-time bidding updates, notifications |

### Frontend

| Technology | Version | Purpose | Why We Chose It |
|------------|---------|---------|-----------------|
| **Nuxt.js** | 3.8+ | Framework | SSR/SSG, file-based routing, excellent DX |
| **Vue.js** | 3.x | UI Library | Reactive, component-based, gentle learning curve |
| **Pinia** | 2.1+ | State Management | Type-safe, devtools support, modular stores |
| **Tailwind CSS** | 3.x | Styling | Utility-first, rapid development, consistent design |
| **TypeScript** | 5.x | Language | Type safety, better IDE support, fewer runtime errors |

### Infrastructure

| Technology | Purpose | When Needed |
|------------|---------|-------------|
| **Nginx** | Reverse proxy, SSL, static files | Production |
| **Docker** | Containerization | Development & Production |
| **GitHub Actions** | CI/CD | All environments |

---

## Application Modules

### Core Modules

```
backend/apps/
├── users/          # User management, authentication, wallet
├── categories/     # Product categories hierarchy
├── products/       # Product catalog, images, inventory
├── bidding/        # Auction system, bids, winners
├── lottery/        # Lottery system, tickets, draws
├── orders/         # Order processing, checkout
├── payments/       # Payment gateway integration
├── referrals/      # Referral codes, discounts
├── affiliates/     # Influencer program
└── audit/          # Activity logging, admin actions
```

### Module Details

#### 1. Users (`apps.users`)
- Custom user model with email authentication
- Role-based access (Admin, Customer)
- Wallet system for internal balance
- Profile management

#### 2. Products (`apps.products`)
- Product CRUD with multiple images
- Category assignment
- Stock management
- Search and filtering

#### 3. Bidding (`apps.bidding`)
- Real-time auction management
- Bid placement with validation
- Auto-closing at end time
- Winner determination
- Payment deadline enforcement

#### 4. Lottery (`apps.lottery`)
- Ticket-based lottery system
- Configurable ticket limits
- Random winner selection
- Stats visibility control
- Wallet-based purchases

#### 5. Payments (`apps.payments`)
- Modular gateway architecture
- Stripe integration (ready)
- Transaction logging
- Refund handling

---

## Scalability Guide

### User Tiers and Infrastructure Requirements

#### Tier 1: Small Scale (1 - 1,000 Users)

**Recommended Setup:**
```
┌─────────────────┐
│   Single VPS    │
│   (4GB RAM)     │
│                 │
│  ├── Nuxt.js    │
│  ├── Django     │
│  ├── PostgreSQL │
│  └── Redis      │
└─────────────────┘
```

| Component | Required? | Reason |
|-----------|-----------|--------|
| PostgreSQL | ✅ Yes | Data persistence, relational integrity |
| Redis | ⚠️ Optional | Can use Django DB cache instead |
| Celery | ❌ No | Use synchronous tasks or cron jobs |
| WebSockets | ❌ No | Use polling every 5-10 seconds |
| CDN | ❌ No | Direct serving is sufficient |

**Cost Estimate:** $5-20/month

**Alternative (Serverless):**
- Frontend: Vercel (free)
- Backend: Render free tier
- Database: Neon/Supabase free tier
- Tasks: Vercel Cron / GitHub Actions

---

#### Tier 2: Medium Scale (1,000 - 10,000 Users)

**Recommended Setup:**
```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Frontend   │     │   Backend   │     │   Workers   │
│  (Vercel/   │────▶│   (Django)  │────▶│  (Celery)   │
│   Nginx)    │     │   2 instances│     │  1-2 workers│
└─────────────┘     └──────┬──────┘     └──────┬──────┘
                           │                   │
                    ┌──────▼──────┐     ┌──────▼──────┐
                    │ PostgreSQL  │     │    Redis    │
                    │  (Managed)  │     │  (Managed)  │
                    └─────────────┘     └─────────────┘
```

| Component | Required? | Reason |
|-----------|-----------|--------|
| PostgreSQL | ✅ Yes | Essential for data |
| Redis | ✅ Yes | Caching, session management, faster response |
| Celery | ✅ Yes | Email sending, bid closing, lottery draws |
| WebSockets | ⚠️ Optional | Improves UX but polling still works |
| CDN | ✅ Yes | Static assets, images |
| Load Balancer | ⚠️ Optional | Single instance can handle with caching |

**Cost Estimate:** $50-150/month

---

#### Tier 3: Large Scale (10,000 - 50,000 Users)

**Recommended Setup:**
```
                         ┌─────────────┐
                         │     CDN     │
                         │ (Cloudflare)│
                         └──────┬──────┘
                                │
┌─────────────┐          ┌──────▼──────┐
│  Frontend   │          │    Load     │
│  (Vercel/   │          │  Balancer   │
│  CloudFront)│          └──────┬──────┘
└─────────────┘                 │
                    ┌───────────┼───────────┐
                    │           │           │
             ┌──────▼───┐ ┌─────▼────┐ ┌────▼─────┐
             │ Django 1 │ │ Django 2 │ │ Django 3 │
             └────┬─────┘ └────┬─────┘ └────┬─────┘
                  │            │            │
                  └────────────┼────────────┘
                               │
          ┌────────────────────┼────────────────────┐
          │                    │                    │
   ┌──────▼──────┐      ┌──────▼──────┐     ┌──────▼──────┐
   │ PostgreSQL  │      │    Redis    │     │   Celery    │
   │  Primary +  │      │   Cluster   │     │  Workers x4 │
   │  Replica    │      │             │     │  + Beat     │
   └─────────────┘      └─────────────┘     └─────────────┘
```

| Component | Required? | Reason |
|-----------|-----------|--------|
| PostgreSQL | ✅ Yes | With read replicas for scaling reads |
| Redis | ✅ Yes | Cluster mode for high availability |
| Celery | ✅ Yes | Multiple workers for parallel processing |
| WebSockets | ✅ Yes | Real-time bidding is critical at scale |
| CDN | ✅ Yes | Global distribution, DDoS protection |
| Load Balancer | ✅ Yes | Distribute traffic across instances |

**Cost Estimate:** $200-500/month

---

#### Tier 4: Enterprise Scale (50,000+ Users)

**Recommended Setup:**
```
                              ┌─────────────────┐
                              │  Global CDN     │
                              │  (CloudFlare)   │
                              └────────┬────────┘
                                       │
         ┌─────────────────────────────┼─────────────────────────────┐
         │                             │                             │
  ┌──────▼──────┐               ┌──────▼──────┐              ┌──────▼──────┐
  │  Region A   │               │  Region B   │              │  Region C   │
  │  (US-East)  │               │  (EU-West)  │              │  (AP-South) │
  └──────┬──────┘               └──────┬──────┘              └──────┬──────┘
         │                             │                             │
    ┌────┴────┐                   ┌────┴────┐                   ┌────┴────┐
    │   K8s   │                   │   K8s   │                   │   K8s   │
    │ Cluster │                   │ Cluster │                   │ Cluster │
    └────┬────┘                   └────┬────┘                   └────┬────┘
         │                             │                             │
    ┌────┴────┐                   ┌────┴────┐                   ┌────┴────┐
    │ DB + R  │                   │ DB + R  │                   │ DB + R  │
    │ Redis   │                   │ Redis   │                   │ Redis   │
    └─────────┘                   └─────────┘                   └─────────┘
```

| Component | Configuration |
|-----------|---------------|
| PostgreSQL | Multi-region with CockroachDB or Citus |
| Redis | Redis Cluster with Sentinel |
| Celery | Auto-scaling workers on Kubernetes |
| WebSockets | Dedicated WebSocket servers |
| Search | Elasticsearch for product search |
| Monitoring | Prometheus + Grafana + Sentry |

**Cost Estimate:** $1,000-5,000+/month

---

## Infrastructure Decision Matrix

### When Do You NEED Each Component?

#### Redis

| Scenario | Need Redis? | Alternative |
|----------|-------------|-------------|
| < 1,000 users, low traffic | ❌ No | Django DB cache |
| Session sharing across servers | ✅ Yes | Sticky sessions (not recommended) |
| Real-time features | ✅ Yes | None |
| Celery task queue | ✅ Yes | Database broker (slow) |
| High-frequency data (bid counts) | ✅ Yes | None efficient |

**Recommendation:** Use Redis when you have > 500 concurrent users OR need real-time features.

---

#### Celery

| Scenario | Need Celery? | Alternative |
|----------|--------------|-------------|
| Send emails | ⚠️ Optional | Synchronous (blocks request) or external service (SendGrid) |
| Auto-close biddings | ⚠️ Optional | Cron job (less precise) |
| Lottery draws | ❌ No | Manual trigger by admin |
| Process payments | ❌ No | Synchronous is fine |
| Generate reports | ⚠️ Optional | Synchronous for small data |
| Bulk operations | ✅ Yes | None efficient |

**Recommendation:**
- **< 5,000 users:** Skip Celery, use cron jobs + synchronous processing
- **> 5,000 users:** Use Celery for better UX and reliability

**Celery Alternatives for Small Scale:**

```python
# Option 1: Django management command + Cron
# crontab: */1 * * * * python manage.py close_ended_biddings

# Option 2: APScheduler (in-process)
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()
scheduler.add_job(close_ended_biddings, 'interval', minutes=1)
scheduler.start()

# Option 3: Huey (lighter than Celery)
# pip install huey
```

---

#### WebSockets (Django Channels)

| Scenario | Need WebSockets? | Alternative |
|----------|------------------|-------------|
| Live bid updates | ⚠️ Optional | Polling every 3-5 seconds |
| Real-time notifications | ⚠️ Optional | Polling or email |
| Live auction countdown | ❌ No | JavaScript client-side timer |
| Chat feature | ✅ Yes | None real-time |
| Live dashboard | ⚠️ Optional | Polling every 10 seconds |

**Recommendation:**
- **< 10,000 users:** Polling is sufficient and simpler
- **> 10,000 users:** WebSockets improve UX significantly

**Polling Implementation:**
```javascript
// Frontend: Poll for bid updates every 3 seconds
setInterval(async () => {
  const response = await fetch(`/api/bidding/${id}/`)
  updateBidDisplay(response.data)
}, 3000)
```

---

## Deployment Options

### Option 1: Vercel + Railway (Recommended for Startups)

```
┌─────────────────┐     ┌─────────────────┐
│     Vercel      │     │    Railway      │
│                 │     │                 │
│  ├── Nuxt.js    │────▶│  ├── Django     │
│  └── CDN        │     │  ├── Celery     │
│                 │     │  ├── PostgreSQL │
│  Free - $20/mo  │     │  └── Redis      │
│                 │     │                 │
│                 │     │  $5 - $50/mo    │
└─────────────────┘     └─────────────────┘
```

**Pros:** Easy setup, automatic scaling, good free tiers
**Cons:** Limited customization, vendor lock-in

---

### Option 2: Single VPS (DigitalOcean/Hetzner)

```
┌─────────────────────────────────┐
│      VPS ($12-48/month)         │
│                                 │
│  ├── Nginx (reverse proxy)      │
│  ├── Nuxt.js (PM2)              │
│  ├── Django (Gunicorn)          │
│  ├── PostgreSQL                 │
│  ├── Redis                      │
│  └── Celery (Supervisor)        │
│                                 │
└─────────────────────────────────┘
```

**Pros:** Full control, cost-effective, no vendor lock-in
**Cons:** Manual management, single point of failure

---

### Option 3: Docker Compose (VPS or Cloud)

```yaml
# docker-compose.prod.yml
services:
  nginx:
    image: nginx:alpine
    ports: ["80:80", "443:443"]

  frontend:
    build: ./frontend

  backend:
    build: ./backend

  celery:
    build: ./backend
    command: celery -A config worker

  celery-beat:
    build: ./backend
    command: celery -A config beat

  postgres:
    image: postgres:15

  redis:
    image: redis:7-alpine
```

**Pros:** Reproducible, easy scaling, works anywhere
**Cons:** Requires Docker knowledge

---

### Option 4: Kubernetes (Enterprise)

**Use when:**
- 50,000+ users
- Need auto-scaling
- Multi-region deployment
- Zero-downtime deployments

**Managed K8s Options:**
- Google GKE
- AWS EKS
- DigitalOcean Kubernetes

---

## Summary: What to Use When

| Users | PostgreSQL | Redis | Celery | WebSockets | Est. Cost |
|-------|------------|-------|--------|------------|-----------|
| 1-1K | ✅ | ❌ | ❌ | ❌ | $0-20/mo |
| 1K-5K | ✅ | ⚠️ | ❌ | ❌ | $20-50/mo |
| 5K-10K | ✅ | ✅ | ⚠️ | ❌ | $50-150/mo |
| 10K-50K | ✅ | ✅ | ✅ | ⚠️ | $150-500/mo |
| 50K+ | ✅ | ✅ | ✅ | ✅ | $500+/mo |

✅ = Required | ⚠️ = Recommended | ❌ = Not needed

---

## Quick Start Recommendations

### For MVP / Launch (< 5,000 users):
1. Deploy frontend on **Vercel** (free)
2. Deploy backend on **Railway** or **Render** ($5-20/mo)
3. Skip Celery - use cron jobs
4. Skip WebSockets - use polling
5. Use managed PostgreSQL

### For Growth (5,000 - 20,000 users):
1. Add Redis for caching
2. Consider Celery for background tasks
3. Implement CDN for static assets
4. Monitor performance with Sentry

### For Scale (20,000+ users):
1. Full infrastructure with Celery + Redis
2. Consider WebSockets for real-time
3. Database read replicas
4. Multiple backend instances
5. Professional monitoring stack

---

## Contact & Support

For architecture questions or scaling assistance, refer to:
- Django Documentation: https://docs.djangoproject.com/
- Nuxt.js Documentation: https://nuxt.com/docs
- Railway Documentation: https://docs.railway.app/

---

*Last Updated: February 2025*
*Version: 1.0*
