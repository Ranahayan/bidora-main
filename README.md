# Bidora - Product Listing & Bidding System

A full-stack e-commerce platform with fixed-price purchasing and auction/bidding capabilities, built with Django Rest Framework and Vue 3.

## Tech Stack

- **Backend**: Django 5.x + Django Rest Framework
- **Frontend**: Vue 3 + Vite + Pinia + Vue Router + Tailwind CSS
- **Database**: PostgreSQL 16
- **Cache/Queue**: Redis
- **Task Queue**: Celery
- **Real-time**: Django Channels (WebSocket)
- **Containerization**: Docker + Docker Compose

## Features

- User authentication (JWT)
- Product management with categories and tags
- Image upload (max 4 per product)
- Real-time bidding system with WebSocket updates
- Instant buy option for bidding products
- Influencer/affiliate referral system with tracking
- Order management
- Admin dashboard
- Audit logging

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Git

### Development Setup

1. Clone the repository:
```bash
cd /home/dev/Desktop/new1/Bidora
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Start all services:
```bash
docker-compose up -d
```

4. Run migrations:
```bash
docker-compose exec backend python manage.py migrate
```

5. Create a superuser:
```bash
docker-compose exec backend python manage.py createsuperuser
```

6. Create initial tags:
```bash
docker-compose exec backend python manage.py shell -c "
from apps.products.models import Tag
Tag.objects.get_or_create(name='sold_out', defaults={'is_system': True})
Tag.objects.get_or_create(name='premium', defaults={'is_system': False})
Tag.objects.get_or_create(name='referral_only', defaults={'is_system': False})
Tag.objects.get_or_create(name='bidding_enabled', defaults={'is_system': False})
print('Tags created!')
"
```

7. Access the applications:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000/api/v1/
   - API Docs: http://localhost:8000/api/docs/
   - Django Admin: http://localhost:8000/admin/

### Useful Commands

```bash
# View logs
docker-compose logs -f backend

# Run tests
docker-compose exec backend pytest

# Stop all services
docker-compose down

# Rebuild containers
docker-compose up -d --build

# Access backend shell
docker-compose exec backend python manage.py shell

# Access database
docker-compose exec db psql -U shoes_user -d shoes_db
```

## Production Deployment

1. Set production environment variables in `.env`

2. Build and start with production config:
```bash
docker-compose -f docker-compose.prod.yml up -d --build
```

3. Collect static files:
```bash
docker-compose -f docker-compose.prod.yml exec backend python manage.py collectstatic --noinput
```

## API Documentation

Once the backend is running, access:
- Swagger UI: http://localhost:8000/api/docs/
- ReDoc: http://localhost:8000/api/redoc/
- OpenAPI Schema: http://localhost:8000/api/schema/

## Project Structure

```
Bidora/
├── backend/                 # Django backend
│   ├── apps/               # Django applications
│   │   ├── users/          # User management & auth
│   │   ├── categories/     # Category management
│   │   ├── products/       # Product & tags
│   │   ├── bidding/        # Bidding system
│   │   ├── referrals/      # Referral system
│   │   ├── orders/         # Order management
│   │   └── audit/          # Audit logging
│   ├── config/             # Django settings
│   ├── core/               # Shared utilities
│   └── requirements/       # Python dependencies
├── frontend/               # Vue 3 frontend
│   ├── src/
│   │   ├── components/     # Vue components
│   │   ├── pages/          # Page components
│   │   ├── layouts/        # Layout components
│   │   ├── stores/         # Pinia stores
│   │   ├── services/       # API services
│   │   ├── router/         # Vue Router config
│   │   └── utils/          # Utilities
│   └── public/
├── docker/                 # Docker configuration
│   ├── backend/
│   ├── frontend/
│   └── nginx/
├── docker-compose.yml      # Development config
├── docker-compose.prod.yml # Production config
└── spec.md                 # Technical specification
```

## License

MIT
