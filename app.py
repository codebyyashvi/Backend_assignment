from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi.responses import JSONResponse
from db.database import close_mongo_connection, connect_to_mongo
from routes.auth import router as auth_router
from routes.dashboard import router as dashboard_router
from routes.records import router as records_router
from routes.users import router as users_router

limiter = Limiter(key_func=get_remote_address)

@asynccontextmanager
async def lifespan(_: FastAPI):
	await connect_to_mongo()
	yield
	await close_mongo_connection()

app = FastAPI(
	title="Finance Data Processing API",
	version="1.0.0",
	description="Backend assignment using FastAPI and MongoDB Atlas",
	lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, lambda request, exc: JSONResponse(
	status_code=429,
	content={"detail": "Too many requests. Please try again later."}
))

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(records_router)
app.include_router(dashboard_router)

@app.get("/")
@limiter.limit("30/minute")
async def root(request: Request):
	return {"message": "Finance backend is running"}

@app.get("/health")
async def health_check():
	return {"status": "ok"}
