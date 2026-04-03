from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo import ReturnDocument
from db.database import records_collection
from middleware.rbac import require_min_role
from schemas.common import UserRole
from schemas.record import RecordCreate, RecordResponse, RecordType, RecordUpdate
from utils.helpers import serialize_mongo_document

router = APIRouter(prefix="/records", tags=["Records"])

@router.post("", response_model=RecordResponse, status_code=status.HTTP_201_CREATED)
async def create_record(
    payload: RecordCreate,
    current_user: dict = Depends(require_min_role(UserRole.ADMIN)),
) -> RecordResponse:
    now = datetime.now(timezone.utc)
    # Convert date to datetime at midnight UTC for MongoDB storage
    date_as_datetime = datetime.combine(payload.date, datetime.min.time(), tzinfo=timezone.utc)
    record_doc = {
        "amount": payload.amount,
        "type": payload.type.value,
        "category": payload.category,
        "date": date_as_datetime,
        "notes": payload.notes,
        "owner_id": current_user["_id"],
        "created_at": now,
        "updated_at": now,
        "is_deleted": False,
        "deleted_at": None,
    }
    result = await records_collection().insert_one(record_doc)
    record_doc["_id"] = str(result.inserted_id)
    return RecordResponse(**serialize_mongo_document(record_doc))

@router.get("", response_model=list[RecordResponse])
async def list_records(
    type: RecordType | None = Query(default=None),
    category: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    search: str | None = Query(default=None, description="Search in category and notes"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: dict = Depends(require_min_role(UserRole.VIEWER)),
) -> list[RecordResponse]:
    filters: dict = {"owner_id": current_user["_id"], "is_deleted": False}
    if type is not None:
        filters["type"] = type.value
    if category is not None:
        filters["category"] = category
    if search is not None:
        filters["$or"] = [
            {"category": {"$regex": search, "$options": "i"}},
            {"notes": {"$regex": search, "$options": "i"}},
        ]
    if start_date or end_date:
        filters["date"] = {}
        if start_date:
            filters["date"]["$gte"] = start_date
        if end_date:
            filters["date"]["$lte"] = end_date

    cursor = records_collection().find(filters).sort("date", -1).skip(skip).limit(limit)
    return [RecordResponse(**serialize_mongo_document(record)) async for record in cursor]

@router.get("/{record_id}", response_model=RecordResponse)
async def get_record(
    record_id: str,
    current_user: dict = Depends(require_min_role(UserRole.VIEWER)),
) -> RecordResponse:
    record = await records_collection().find_one({"_id": _id_filter(record_id), "owner_id": current_user["_id"], "is_deleted": False})
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    return RecordResponse(**serialize_mongo_document(record))


@router.patch("/{record_id}", response_model=RecordResponse)
async def update_record(
    record_id: str,
    payload: RecordUpdate,
    current_user: dict = Depends(require_min_role(UserRole.ADMIN)),
) -> RecordResponse:
    updates = payload.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No changes provided")
    if "type" in updates:
        updates["type"] = updates["type"].value
    # Convert date to datetime for MongoDB storage
    if "date" in updates and isinstance(updates["date"], date):
        updates["date"] = datetime.combine(updates["date"], datetime.min.time(), tzinfo=timezone.utc)
    updates["updated_at"] = datetime.now(timezone.utc)

    result = await records_collection().find_one_and_update(
        {"_id": _id_filter(record_id), "owner_id": current_user["_id"], "is_deleted": False},
        {"$set": updates},
        return_document=ReturnDocument.AFTER,
    )
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    return RecordResponse(**serialize_mongo_document(result))

@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_record(
    record_id: str,
    current_user: dict = Depends(require_min_role(UserRole.ADMIN)),
) -> None:
    result = await records_collection().find_one_and_update(
        {"_id": _id_filter(record_id), "owner_id": current_user["_id"], "is_deleted": False},
        {"$set": {"is_deleted": True, "deleted_at": datetime.now(timezone.utc)}},
    )
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")

def _id_filter(record_id: str):
    from bson import ObjectId

    if ObjectId.is_valid(record_id):
        return ObjectId(record_id)
    return record_id
