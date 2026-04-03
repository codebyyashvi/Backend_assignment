from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, status, Request
from db.database import users_collection
from schemas.auth import LoginRequest, TokenResponse
from schemas.user import UserCreate, UserResponse
from utils.auth import create_access_token, get_current_user, hash_password, verify_password
from utils.helpers import serialize_mongo_document

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(request: Request, payload: UserCreate) -> UserResponse:
	existing = await users_collection().find_one({"email": payload.email})
	if existing:
		raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")

	now = datetime.now(timezone.utc)
	user_doc = {
		"_id": str(uuid4()),
		"name": payload.name,
		"email": payload.email,
		"hashed_password": hash_password(payload.password),
		"role": "viewer",
		"is_active": True,
		"created_at": now,
		"updated_at": now,
	}
	await users_collection().insert_one(user_doc)
	return UserResponse(**serialize_mongo_document(user_doc))

@router.post("/bootstrap-admin", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def bootstrap_admin(request: Request, payload: UserCreate) -> UserResponse:
	admin_exists = await users_collection().find_one({"role": "admin"})
	if admin_exists:
		raise HTTPException(
			status_code=status.HTTP_409_CONFLICT,
			detail="Admin already exists. Use admin user-management endpoints.",
		)

	existing = await users_collection().find_one({"email": payload.email})
	if existing:
		raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")

	now = datetime.now(timezone.utc)
	user_doc = {
		"_id": str(uuid4()),
		"name": payload.name,
		"email": payload.email,
		"hashed_password": hash_password(payload.password),
		"role": "admin",
		"is_active": True,
		"created_at": now,
		"updated_at": now,
	}
	await users_collection().insert_one(user_doc)
	return UserResponse(**serialize_mongo_document(user_doc))

@router.post("/login", response_model=TokenResponse)
async def login(request: Request, payload: LoginRequest) -> TokenResponse:
	user = await users_collection().find_one({"email": payload.email})
	if not user:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

	if not verify_password(payload.password, user["hashed_password"]):
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

	if not user.get("is_active", False):
		raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")

	token = create_access_token(subject=str(user["_id"]))
	return TokenResponse(access_token=token)

@router.get("/me", response_model=UserResponse)
async def me(current_user: dict = Depends(get_current_user)) -> UserResponse:
	return UserResponse(**current_user)
