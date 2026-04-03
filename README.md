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
- Search support for category and notes (case-insensitive regex search)
- Soft delete functionality (records marked as deleted instead of hard delete)
- Data fields:
  - amount
  - type (`income`/`expense`)
  - category
  - date
  - notes
  - is_deleted (soft delete flag)
  - deleted_at (timestamp)

3. Dashboard Summary APIs
- Total income
- Total expense
- Net balance
- Category-wise totals
- Recent activity (excludes soft-deleted records)
- Monthly trends (excludes soft-deleted records)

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

7. Rate Limiting
- Slowapi integration for rate limiting
- 30 requests per minute on root endpoint
- Customizable per-endpoint rate limits

8. Testing
- Comprehensive unit and integration tests using pytest + httpx
- Test coverage for:
  - Authentication (register, login, get current user)
  - Records (CRUD, soft delete, search, filtering)
  - Dashboard (summary, filtering)
  - Users (admin management)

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
- `GET /records` (viewer+) - supports filtering by type, category, date range, and search (category/notes)
- `GET /records/{record_id}` (viewer+)
- `PATCH /records/{record_id}` (admin)
- `DELETE /records/{record_id}` (admin) - soft delete (marked as deleted, not hard deleted)

Dashboard:
- `GET /dashboard/summary` (analyst+)

## Optional Enhancements

### ✅ Implemented

1. **Authentication using tokens or sessions**
   - JWT (JSON Web Tokens) with 120-minute expiration
   - Bearer token authentication

2. **Pagination for record listing**
   - `skip` and `limit` query parameters
   - Customizable limit (1-500, default 100)

3. **Search support**
   - `search` query parameter for records
   - Searches in category and notes fields (case-insensitive)
   - Uses MongoDB regex matching

4. **Soft delete functionality**
   - Records have `is_deleted` flag and `deleted_at` timestamp
   - Deleted records excluded from all queries and dashboard
   - Records can be preserved for audit trails

5. **Rate limiting**
   - Slowapi integration
   - 30 requests/minute on root endpoint
   - Customizable per-endpoint limits

6. **Unit tests and integration tests**
   - pytest + httpx test suite
   - Coverage for authentication, records, dashboard, and users
   - Located in `tests/` directory

7. **API documentation**
   - Auto-generated Swagger UI (`/docs`)
   - ReDoc documentation (`/redoc`)

### 📋 Additional Enhancements You Could Add

- Refresh tokens
- Full pagination metadata (total count, page info, etc.)
- Audit logs for deletions/modifications
- Advanced analytics and reporting

## Running Tests

```bash
# Install test dependencies (already in requirements.txt)
pip install -r requirements.txt

# Run all tests
pytest

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=.
```
