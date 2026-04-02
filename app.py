from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db.database import close_mongo_connection, connect_to_mongo
from routes.auth import router as auth_router
from routes.dashboard import router as dashboard_router
from routes.records import router as records_router
from routes.users import router as users_router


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
async def root():
	return {"message": "Finance backend is running"}


@app.get("/health")
async def health_check():
	return {"status": "ok"}
