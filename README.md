# Finance Data Processing and Access Control Backend

FastAPI + MongoDB Atlas backend for a finance dashboard with role-based access control, financial record management, and dashboard summaries.

## Tech Stack

- FastAPI
- MongoDB Atlas (via Motor)
- JWT authentication
- Pydantic validation

## Features Implemented

1. User and Role Management
- User registration and login
- One-time bootstrap endpoint for first admin account
- Admin-only user management (create/list/update/delete)
- User activation/deactivation support
- Role model:
  - `viewer`: read-only records
  - `analyst`: records + dashboard insights
  - `admin`: full access (users + records CRUD)

2. Financial Records Management
- Create, read, update, delete records
- Filters for type, category, date range
- Data fields:
  - amount
  - type (`income`/`expense`)
  - category
  - date
  - notes

3. Dashboard Summary APIs
- Total income
- Total expense
- Net balance
- Category-wise totals
- Recent activity
- Monthly trends

4. Access Control
- Central role guard dependency in `middleware/rbac.py`
- JWT-based current-user auth dependency
- Inactive users are blocked

5. Validation and Error Handling
- Input schema validation through Pydantic
- Consistent HTTP status codes (`400`, `401`, `403`, `404`, `409`)
- Protection against invalid operations (empty updates, duplicate emails, non-existent resources)

6. Data Persistence
- MongoDB Atlas collections:
  - `users`
  - `records`
- Startup indexes:
  - unique email for users
  - owner/date index for records

## Project Structure

- `app.py` - FastAPI app, router registration, startup/shutdown lifecycle
- `db/database.py` - Mongo connection management and collection access
- `routes/auth.py` - register, bootstrap admin, login, me
- `routes/users.py` - admin-only user management
- `routes/records.py` - records CRUD + filtering
- `routes/dashboard.py` - summary analytics endpoint
- `middleware/rbac.py` - role access guard
- `schemas/` - request/response models
- `utils/auth.py` - password hashing, JWT, current-user dependency
- `utils/helpers.py` - serialization helpers for Mongo documents

## Environment Variables

Create/update `.env`:

```env
MONGO_URI=your_mongodb_atlas_connection_string
DB_NAME=finance_db
JWT_SECRET=your_strong_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=120
```

## Setup and Run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Open docs:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## API Overview

Authentication:
- `POST /auth/register`
- `POST /auth/bootstrap-admin` (one-time)
- `POST /auth/login`
- `GET /auth/me`

Users (admin):
- `POST /users`
- `GET /users`
- `PATCH /users/{user_id}`
- `DELETE /users/{user_id}`

Records:
- `POST /records` (admin)
- `GET /records` (viewer+)
- `GET /records/{record_id}` (viewer+)
- `PATCH /records/{record_id}` (admin)
- `DELETE /records/{record_id}` (admin)

Dashboard:
- `GET /dashboard/summary` (analyst+)

## Assumptions and Tradeoffs

- Records are global and visible to all authenticated users with read permission.
- Only admins can mutate records.
- First admin is created via one-time bootstrap endpoint.
- Pagination is minimal (`limit` query param on records list).

## Optional Enhancements You Can Add

- Refresh tokens
- Full pagination (`skip` + `limit`) and metadata
- Unit/integration tests (pytest + httpx)
- Rate limiting
- Audit logs and soft delete
