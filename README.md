# Inventory Management System — Backend

A modular REST API built with Python, FastAPI, SQLAlchemy, Pydantic, MySQL, and Alembic. It provides the backend for a React inventory management application.

## Features

- Product, category, and user CRUD operations
- Product SKU, category slug, and user email uniqueness
- Product-category one-to-many relationship with nested category responses
- Search by product name/SKU, category name/slug, and user name/email
- Product category filtering and active/inactive category filtering
- Partial updates for stock and category status
- Dashboard inventory statistics
- Request validation, HTTP error responses, and persistent MySQL storage
- Database migrations and interactive Swagger documentation

## Technology stack

Python, FastAPI, Uvicorn, SQLAlchemy 2, Pydantic 2, PyMySQL, Alembic, MySQL, pydantic-settings.

## Project structure

```text
backend/
├── app/
│   ├── main.py
│   ├── dependencies.py
│   ├── core/config.py
│   ├── database/connection.py
│   ├── models/
│   │   ├── user.py
│   │   ├── product.py
│   │   └── category.py
│   ├── schemas/
│   │   ├── user.py
│   │   ├── product.py
│   │   ├── category.py
│   │   └── dashboard.py
│   ├── routers/
│   │   ├── users.py
│   │   ├── products.py
│   │   ├── category.py
│   │   └── dashboard.py
│   └── services/
│       ├── user_service.py
│       ├── product_service.py
│       ├── category_service.py
│       └── dashboard_service.py
├── alembic/
│   ├── versions/
│   └── env.py
├── alembic.ini
├── requirements.txt
├── .env.example
└── README.md
```

## Local installation

### Prerequisites

- Python 3.11 or newer recommended
- MySQL (Laragon is suitable for Windows development)
- PowerShell or another terminal

Run the following commands from the backend directory.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If a requirements file has not yet been generated, install the project dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn sqlalchemy pymysql python-dotenv email-validator alembic pydantic-settings
.\.venv\Scripts\python.exe -m pip freeze > requirements.txt
```

### Database setup

Start MySQL in Laragon. In HeidiSQL or another MySQL client, create the database if it does not already exist:

```sql
CREATE DATABASE IF NOT EXISTS fastapi_lesson9
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Create a `.env` file in the backend root (or copy `.env.example` if available):

```dotenv
APP_NAME=Inventory Management API
APP_VERSION=1.0.0
APP_DEBUG=True
API_PREFIX=/api/v1
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=fastapi_lesson9
```

The blank root password is an example for local Laragon only. Adjust credentials to your installation. Never commit `.env` or use these credentials in production.

### Database migrations

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic current
```

For future model changes, generate a revision, review it, and apply it:

```powershell
.\.venv\Scripts\python.exe -m alembic revision --autogenerate -m "describe model changes"
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Do not generate new initial migrations when setting up an existing repository. Back up important data before schema changes or downgrades.

### Start the API

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

| Resource | URL |
|---|---|
| API base | http://127.0.0.1:8000/api/v1 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| Health check | http://127.0.0.1:8000/health |

## CORS

Configure `CORSMiddleware` in `app/main.py` to allow the frontend development origins `http://localhost:5173` and `http://127.0.0.1:5173`. Add the actual frontend origin for other environments. CORS is not authentication.

## API reference

All paths below are relative to `/api/v1`.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/products` | List products; optional `search`, `category_id` |
| GET | `/products/{id}` | Get a product with category information |
| POST | `/products` | Create product |
| PUT | `/products/{id}` | Replace editable product fields |
| PATCH | `/products/{id}` | Partially update product |
| DELETE | `/products/{id}` | Delete product |
| GET | `/categories` | List categories; optional `search`, `is_active` |
| GET | `/categories/{id}` | Get category |
| GET | `/categories/slug/{slug}` | Get category by slug |
| GET | `/categories/slug/{slug}/products` | List products by category slug |
| POST | `/categories` | Create category |
| PUT | `/categories/{id}` | Replace editable category fields |
| PATCH | `/categories/{id}` | Partially update category |
| DELETE | `/categories/{id}` | Delete category, preserving products |
| GET | `/users` | List users; optional `search` |
| GET | `/users/{id}` | Get user |
| POST | `/users` | Create user |
| PUT | `/users/{id}` | Replace editable user fields |
| PATCH | `/users/{id}` | Partially update user |
| DELETE | `/users/{id}` | Delete user |
| GET | `/dashboard/stats` | Inventory statistics |

### Example product request

`POST /api/v1/products`

```json
{
  "name": "Mechanical Keyboard",
  "sku": "KB-001",
  "description": "Wireless keyboard",
  "price": "2500.00",
  "stock": 10,
  "category_id": 1
}
```

Create a category first and use its actual ID. Price uses a decimal value and may be serialized as a string. Send `category_id: null` to leave a product uncategorized or clear its category using PATCH.

### Search and filtering

```text
GET /api/v1/products?search=keyboard&category_id=1
GET /api/v1/categories?is_active=true
GET /api/v1/categories/slug/electronics/products
```

### Quick stock update

`PATCH /api/v1/products/1`

```json
{"stock": 15}
```

This sets an absolute stock value; concurrent stock adjustments require additional atomic update logic.

### HTTP status codes

| Status | Meaning |
|---|---|
| 200 | Successful read or update |
| 201 | Record created |
| 204 | Record deleted; no response body |
| 404 | Record or referenced category not found |
| 409 | Database constraint conflict |
| 422 | Request validation failed |

## Database relationships

```mermaid
erDiagram
    CATEGORY o|--o{ PRODUCT : contains
    CATEGORY {
        int id PK
        string name
        string slug UK
        text description
        boolean is_active
    }
    PRODUCT {
        int id PK
        int category_id FK
        string name
        string sku UK
        text description
        decimal price
        int stock
    }
    USER {
        int id PK
        string name
        string email UK
    }
```

The nullable `products.category_id` foreign key uses `ON DELETE SET NULL`, so deleting a category preserves its products. Related category data is loaded with SQLAlchemy eager loading. Users are independent records, not login accounts.

## Testing

Use Swagger UI or Postman to verify CRUD, duplicate constraints, invalid payloads, category assignment and removal, filtering, and dashboard statistics. Verify persistence in HeidiSQL and after restarting the API. The project owner reported passing the Lesson 10 assessment and all 21 relationship checks; automated test coverage is not established.

## Current limitations and roadmap

This is a development/portfolio application. Authentication, authorization, automated tests, production security, pagination, and concurrency-safe stock adjustments are future improvements. Do not expose the unauthenticated API publicly.
