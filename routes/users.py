from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo import ReturnDocument

from db.database import users_collection
from middleware.rbac import require_min_role
from schemas.common import UserRole
from schemas.user import UserAdminCreate, UserResponse, UserUpdate
from utils.auth import hash_password
from utils.helpers import serialize_mongo_document

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserAdminCreate,
    _: dict = Depends(require_min_role(UserRole.ADMIN)),
) -> UserResponse:
    existing = await users_collection().find_one({"email": payload.email})
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")

    now = datetime.now(timezone.utc)
    user_doc = {
        "_id": str(uuid4()),
        "name": payload.name,
        "email": payload.email,
        "hashed_password": hash_password(payload.password),
        "role": payload.role.value,
        "is_active": payload.is_active,
        "created_at": now,
        "updated_at": now,
    }
    await users_collection().insert_one(user_doc)
    return UserResponse(**serialize_mongo_document(user_doc))


@router.get("", response_model=list[UserResponse])
async def list_users(
    is_active: bool | None = Query(default=None),
    role: UserRole | None = Query(default=None),
    _: dict = Depends(require_min_role(UserRole.ADMIN)),
) -> list[UserResponse]:
    filters: dict = {}
    if is_active is not None:
        filters["is_active"] = is_active
    if role is not None:
        filters["role"] = role.value

    users_cursor = users_collection().find(filters).sort("created_at", -1)
    users = [UserResponse(**serialize_mongo_document(user)) async for user in users_cursor]
    return users


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    payload: UserUpdate,
    _: dict = Depends(require_min_role(UserRole.ADMIN)),
) -> UserResponse:
    updates = payload.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No changes provided")

    if "role" in updates:
        updates["role"] = updates["role"].value

    updates["updated_at"] = datetime.now(timezone.utc)

    result = await users_collection().find_one_and_update(
        {"_id": user_id},
        {"$set": updates},
        return_document=ReturnDocument.AFTER,
    )
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    return UserResponse(**serialize_mongo_document(result))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    _: dict = Depends(require_min_role(UserRole.ADMIN)),
) -> None:
    result = await users_collection().delete_one({"_id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
