from datetime import date, datetime

from bson import ObjectId


def to_object_id(id_str: str) -> ObjectId:
    if not ObjectId.is_valid(id_str):
        raise ValueError("Invalid id format")
    return ObjectId(id_str)


def serialize_mongo_document(document: dict) -> dict:
    serialized = document.copy()
    if "_id" in serialized:
        serialized["_id"] = str(serialized["_id"])
    if "owner_id" in serialized:
        serialized["owner_id"] = str(serialized["owner_id"])

    # Ensure date-only field is kept as date if Mongo returns datetime.
    if "date" in serialized and isinstance(serialized["date"], datetime):
        serialized["date"] = serialized["date"].date()
    if "date" in serialized and isinstance(serialized["date"], date):
        serialized["date"] = serialized["date"]

    return serialized
