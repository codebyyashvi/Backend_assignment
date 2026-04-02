import os
from typing import Optional

from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection, AsyncIOMotorDatabase

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "finance_db")

_client: Optional[AsyncIOMotorClient] = None
_database: Optional[AsyncIOMotorDatabase] = None


async def connect_to_mongo() -> None:
	"""Create Mongo client and ensure useful indexes exist."""
	global _client, _database
	if _client is None:
		if not MONGO_URI:
			raise RuntimeError("MONGO_URI is not configured in environment variables")

		_client = AsyncIOMotorClient(MONGO_URI)
		_database = _client[DB_NAME]

		await users_collection().create_index("email", unique=True)
		await records_collection().create_index([("owner_id", 1), ("date", -1)])


async def close_mongo_connection() -> None:
	global _client, _database
	if _client is not None:
		_client.close()
		_client = None
		_database = None


def get_database() -> AsyncIOMotorDatabase:
	if _database is None:
		raise RuntimeError("Database connection is not initialized")
	return _database


def users_collection() -> AsyncIOMotorCollection:
	return get_database()["users"]


def records_collection() -> AsyncIOMotorCollection:
	return get_database()["records"]