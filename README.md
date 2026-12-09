# NEXLOOP EduTech — Backend

Internship management platform backend. **Phase 1: Project Foundation.**

Stack: Django 5 · Django Ninja · PostgreSQL 16 · Redis 7 · Celery · Simple JWT · Docker Compose.

## Phase 1 scope

Included:
- Django project skeleton (`config/`)
- Environment-based settings (dev / prod)
- PostgreSQL wiring
- Django Ninja with OpenAPI + Swagger UI
- JWT authentication integrated with Django Ninja (explicitly tested)
- Redis + Celery wiring (no business tasks yet)
- Docker Compose (db, redis, web, celery, celery-beat)
- `GET /api/v1/health/` (DB + Redis liveness probe)
- Test suite (environment, health, JWT)

Explicitly **not** included in Phase 1: student registration, payments, Razorpay,
Brevo, document generation, any frontend code.

## Prerequisites

- Docker + Docker Compose
- (Optional, for local non-Docker dev) Python 3.11+

## Setup (Docker)

```bash
cp .env.example .env
# edit .env — at minimum set DJANGO_SECRET_KEY and POSTGRES_PASSWORD
docker compose build
docker compose up -d


```
API base: http://localhost:8000/api/v1/

Swagger UI: http://localhost:8000/api/docs/

OpenAPI JSON: http://localhost:8000/api/openapi.json

Health: http://localhost:8000/api/v1/health/