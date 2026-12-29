# Yum Restaurant Management System

A full-stack restaurant management application for managing day-to-day restaurant operations from a single interface. The project combines a React frontend with a Django REST Framework API and a Docker Compose development environment.

> **Project status:** Under active development. Features and deployment configuration may change as the application is tested and expanded.

## Overview

Yum Restaurant is designed to bring core restaurant workflows together, including customer accounts, menu management, order processing, kitchen operations, reservations, inventory, payments, receipts, and management reporting.

The application has role-aware workflows: customers work with their own account and orders, while staff and administrators have access to operational management features according to their permissions.

## Key capabilities

- **Authentication and customer accounts** — customer registration and login, with customer profiles.
- **Menu management** — menu categories and items, pricing, availability, and images.
- **Order management** — create and track orders, order items, quantities, totals, and order status.
- **Kitchen operations** — kitchen-facing order workflow.
- **Reservations** — reservation management.
- **Inventory** — ingredients and stock movement records.
- **Payments and receipts** — payment and receipt management.
- **Dashboard and reports** — operational summary data for the management dashboard.
- **Role-based access** — staff-only management endpoints protected by Django REST Framework permissions.

The exact workflows available in the interface depend on the current implementation and account permissions.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | React 19, Vite, JavaScript, Lucide React |
| Backend | Python 3.12, Django 6.1, Django REST Framework |
| Database | PostgreSQL 16 |
| Cache / messaging | Redis 7, Django Channels, channels-redis |
| ASGI server | Daphne |
| Containerization | Docker, Docker Compose |
| Web server | Nginx (frontend container) |

## Architecture

```text
yum-restaurant/
├── backend/
│   ├── accounts/       # Authentication and customer profiles
│   ├── employees/      # Employee management
│   ├── inventory/      # Ingredients and stock movements
│   ├── kitchen/        # Kitchen order workflows
│   ├── menu/           # Categories and menu items
│   ├── orders/         # Orders and order items
│   ├── payments/       # Payment records
│   ├── receipts/       # Receipts
│   ├── reports/        # Dashboard reporting
│   ├── reservations/   # Reservations
│   └── config/         # Django project settings and API routes
├── frontend/
│   └── src/
│       ├── components/
│       ├── pages/
│       └── services/
├── docker-compose.yml
└── README.md
```

## Getting started with Docker

### Prerequisites

Install the following:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or Docker Engine with the Compose plugin)
- [Git](https://git-scm.com/)

### 1. Clone the repository

```bash
git clone https://github.com/jpngoga/Yum-restaurant.git
cd Yum-restaurant
```

### 2. Create the backend environment file

The Compose configuration expects `backend/.env`. Start from the committed example:

```bash
cp backend/.env.example backend/.env
```

Open `backend/.env` and set a unique Django `SECRET_KEY`, an appropriate `DEBUG` value, and the database credentials for your environment.

For the default local Compose configuration:

- `DB_HOST=db`
- `DB_PORT=5432`
- `DB_NAME` must match `POSTGRES_DB` (default: `yum_restaurant`)
- `DB_USER` must match `POSTGRES_USER` (default: `yum_user`)
- `DB_PASSWORD` must match `POSTGRES_PASSWORD` (default: `yum_pass`)

The PostgreSQL container's defaults are intended for local development only. Use strong credentials outside a local development environment. Do not commit `backend/.env` or put real secrets in source control.

### 3. Build and start the services

From the repository root:

```bash
docker compose up --build
```

Docker Compose starts:

| Service | Local address | Purpose |
| --- | --- | --- |
| Frontend | http://localhost:5173 | React application served by Nginx |
| Backend | http://localhost:8000 | Django ASGI application and API |
| PostgreSQL | localhost:5433 | Application database (container port 5432) |
| Redis | localhost:6379 | Cache and Channels messaging |

The backend waits for PostgreSQL and Redis health checks before starting.

### 4. Apply database migrations

In a second terminal, run:

```bash
docker compose exec backend python manage.py migrate
```

### 5. Create an administrator account

```bash
docker compose exec backend python manage.py createsuperuser
```

Follow the prompts to create the Django administrator account. The Django admin site is available at:

http://localhost:8000/admin/

### 6. Open the application

Visit http://localhost:5173 in your browser and register or sign in.

To stop the services:

```bash
docker compose down
```

To stop the services and remove the local PostgreSQL volume (this permanently deletes the database data stored in that volume):

```bash
docker compose down -v
```

## Local development without Docker

Docker Compose is the documented and recommended development path because it provides PostgreSQL and Redis alongside the application.

For separate frontend development, install the frontend dependencies and run Vite:

```bash
cd frontend
npm ci
npm run dev
```

For backend development, use Python 3.12, install the packages in `backend/requirements.txt`, configure the required environment variables and services, then run Django management commands from the `backend/` directory.

## API

The REST API is served under:

```text
http://localhost:8000/api/
```

The current API route configuration includes these resource groups:

| Resource | Route |
| --- | --- |
| Authentication | `/api/auth/register/`, `/api/auth/login/` |
| Menu categories | `/api/categories/` |
| Menu items | `/api/menu/` |
| Customers | `/api/customers/` |
| Orders | `/api/orders/`, `/api/order-items/` |
| Kitchen | `/api/kitchen/` |
| Reservations | `/api/reservations/` |
| Inventory | `/api/ingredients/`, `/api/stock-movements/` |
| Payments | `/api/payments/` |
| Employees | `/api/employees/` |
| Receipts | `/api/receipts/` |
| Dashboard report | `/api/reports/dashboard/` |

Django REST Framework's browsable API may be available depending on the current settings and authentication.

## Useful development commands

Run these from the repository root:

```bash
# Check Django configuration
docker compose exec backend python manage.py check

# Apply migrations
docker compose exec backend python manage.py migrate

# Run backend tests
docker compose exec backend python manage.py test

# Build the frontend
cd frontend && npm run build
```

## Configuration and security notes

- Keep secrets in your local `backend/.env` file or your deployment platform's secret manager.
- `backend/.env.example` documents the environment variables required by the project; replace all example values before running outside a disposable local environment.
- Set `DEBUG=False` in production and configure `ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS` for the actual deployment domains.
- Use a strong, unique database password and Django secret key.
- Configure persistent storage and backups for PostgreSQL before handling real operational data.
- The default Compose database credentials and local URLs are for development, not production.
- Review authentication, authorization, logging, backups, static/media file storage, and HTTPS configuration before production deployment.

## Contributing

Contributions and constructive feedback are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-change`.
3. Make focused changes and test them.
4. Commit your work with a clear message.
5. Open a pull request describing the change and how it was tested.

## License

No license has been specified in this repository yet. Unless a license is added, the project should not be assumed to grant permission to reuse, modify, or distribute its code.

## Repository

[https://github.com/jpngoga/Yum-restaurant](https://github.com/jpngoga/Yum-restaurant)
