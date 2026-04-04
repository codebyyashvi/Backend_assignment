# Finance Data Processing and Access Control Backend

FastAPI + MongoDB Atlas backend for a finance dashboard with role-based access control, financial record management, and dashboard summaries.

## Live Deployment

🚀 **Deployed on Render:** https://finance-dashboard-4jsu.onrender.com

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

## Complete Workflow Guide

**Quick Start:**
1. **Create first admin**: `POST /auth/bootstrap-admin` with name, email, password
2. **Login**: `POST /auth/login` to get JWT token
3. **Use in requests**: Add `Authorization: Bearer {token}` header
4. **Access based on role**: Viewer (read), Analyst (read + dashboard), Admin (all CRUD)

**Role Permissions:**

| Endpoint | Viewer | Analyst | Admin |
|----------|--------|---------|-------|
| `GET /records` | ✅ | ✅ | ✅ |
| `POST /records` | ❌ | ❌ | ✅ |
| `PATCH /records` | ❌ | ❌ | ✅ |
| `DELETE /records` | ❌ | ❌ | ✅ |
| `GET /dashboard/summary` | ❌ | ✅ | ✅ |
| `POST/PATCH/DELETE /users` | ❌ | ❌ | ✅ |



#### System Architecture Flow

```mermaid
graph TD
    A["Client<br/>(Browser/Thunder Client)"] -->|HTTP Request| B["FastAPI Application<br/>(uvicorn ASGI Server)"]
    B -->|Routes| C["Auth Route<br/>/auth/*"]
    B -->|Routes| D["Records Route<br/>/records"]
    B -->|Routes| E["Dashboard Route<br/>/dashboard"]
    C --> F["JWT Authentication<br/>(utils/auth.py)"]
    D --> F
    E --> F
    F -->|verify token| G["Role-Based Access Control<br/>(middleware/rbac.py)"]
    G -->|query/update| H["MongoDB Atlas Cloud<br/>(motor async driver)"]
    H -->|users collection| I["users"]
    H -->|records collection| J["records"]
    G -->|Response| A
```

#### Authentication Flow

```mermaid
flowchart TD
    A["User Registers<br/>POST /auth/register"] --> B["Validate Input Data"]
    B --> C{"Email Already<br/>Exists?"}
    C -->|Yes| D["409 Conflict Error"]
    C -->|No| E["Hash Password<br/>(bcrypt)"]
    E --> F["Insert User in DB<br/>(MongoDB)"]
    F --> G["Return User<br/>(201 Created)"]
    
    H["User Logs In<br/>POST /auth/login"] --> I["Verify Email & Password"]
    I --> J{"Credentials<br/>Valid?"}
    J -->|No| K["401 Unauthorized"]
    J -->|Yes| L["Create JWT Token<br/>(120 min expiry)"]
    L --> M["Return Token & User<br/>(200 OK)"]
```

#### Record Management Flow

```mermaid
flowchart TD
    A["POST /records<br/>(with JWT token)"] --> B["Auth Check<br/>Token Valid?"]
    B -->|No| B1["401 Unauthorized"]
    B -->|Yes| C["User Active?"]
    C -->|No| C1["401 Unauthorized"]
    C -->|Yes| D["Role Check<br/>(Admin Only?)"]
    D -->|No| D1["403 Forbidden"]
    D -->|Yes| E["Validate Input<br/>(Pydantic Schema)"]
    E -->|Invalid| E1["400 Bad Request"]
    E -->|Valid| F["Insert into MongoDB<br/>(with timestamps)"]
    F --> G["Return Created Record<br/>(201 Created)"]
    
    H["DELETE /records/{id}<br/>(Same Auth Checks)"] --> I["Find Record by ID"]
    I --> J["Set is_deleted = true<br/>Set deleted_at = now()"]
    J --> K["Return 204 No Content<br/>(Soft Delete)"]
```

#### Role-Based Access Control Flow

```mermaid
flowchart TD
    A["User Request"] --> B["Extract JWT from Header"]
    B --> C["Decode JWT<br/>(HS256 algo)"]
    C --> D{"Token<br/>Valid?"}
    D -->|No| E["401 Unauthorized"]
    D -->|Yes| F["Query User from DB"]
    F --> G{"User<br/>Active?"}
    G -->|No| H["401 Unauthorized"]
    G -->|Yes| I["Get user.role"]
    I --> J["Check Endpoint<br/>Permission"]
    J --> K{"Role has<br/>Permission?"}
    K -->|No| L["403 Forbidden"]
    K -->|Yes| M["Execute Route Logic"]
    M --> N["Return Response"]
    
    style E fill:#ff6b6b
    style H fill:#ff6b6b
    style L fill:#ff6b6b
    style N fill:#51cf66
```

#### Complete Application Workflow

```mermaid
flowchart TD
    A["PHASE 1: Initial Setup"] --> A1["POST /auth/bootstrap-admin<br/>(Create first admin)"]
    A1 --> A2["Admin Created ✓"]
    
    A2 --> B["PHASE 2: Team Setup<br/>(Admin)"]
    B --> B1["Admin logs in<br/>POST /auth/login"]
    B1 --> B2["Get JWT Token"]
    B2 --> B3["Create Users<br/>POST /users x3"]
    B3 --> B4["Users Created ✓"]
    
    B4 --> C["PHASE 3: Data Entry<br/>(Admin)"]
    C --> C1["Add Financial Data<br/>POST /records x10"]
    C1 --> C2["Records Stored ✓"]
    
    C2 --> D["PHASE 4: Team Usage"]
    D --> D1["Analyst"]
    D --> D2["Viewer"]
    D --> D3["Admin"]
    
    D1 --> D1A["View Records"]
    D1A --> D1B["Filter/Search"]
    D1B --> D1C["Dashboard Insights"]
    
    D2 --> D2A["View Records<br/>(Read-only)"]
    D2A --> D2B["No Dashboard"]
    
    D3 --> D3A["Full Control"]
    D3A --> D3B["Records CRUD"]
    D3B --> D3C["Users Management"]
    D3C --> D3D["Deletion Ops"]
    
    D1C --> E["PHASE 5: Analytics"]
    E --> E1["GET /dashboard/summary"]
    E1 --> E2["View Insights<br/>- Income Total<br/>- Expense Total<br/>- Category Breakdown<br/>- Monthly Trends"]
    
    E2 --> F["PHASE 6: Updates"]
    F --> F1["Admin Updates<br/>PATCH /records/{id}"]
    F1 --> F2["Record Updated ✓"]
    
    F2 --> G["PHASE 7: Cleanup"]
    G --> G1["Admin Deletes<br/>DELETE /records/{id}"]
    G1 --> G2["Soft Delete<br/>(Preserved in DB)"]
    
    style A fill:#e3f2fd
    style B fill:#f3e5f5
    style C fill:#fce4ec
    style D fill:#fff3e0
    style E fill:#e0f2f1
    style F fill:#f1f8e9
    style G fill:#ede7f6
```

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
