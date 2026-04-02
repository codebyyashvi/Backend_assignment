import hashlib
import os
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from db.database import users_collection
from utils.helpers import serialize_mongo_document

JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120"))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def verify_password(plain_password: str, hashed_password: str) -> bool:
	# Hash the plain password first to ensure it's under 72 bytes (bcrypt limit)
	hashed_input = hashlib.sha256(plain_password.encode()).hexdigest()
	return pwd_context.verify(hashed_input, hashed_password)


def hash_password(password: str) -> str:
	# Hash the password first using SHA256 to ensure it's always under 72 bytes (bcrypt's limit)
	hashed = hashlib.sha256(password.encode()).hexdigest()
	return pwd_context.hash(hashed)


def create_access_token(subject: str) -> str:
	now = datetime.now(timezone.utc)
	expire = now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
	payload = {
		"sub": subject,
		"iat": int(now.timestamp()),
		"exp": int(expire.timestamp()),
	}
	return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
	credentials_exception = HTTPException(
		status_code=status.HTTP_401_UNAUTHORIZED,
		detail="Could not validate credentials",
		headers={"WWW-Authenticate": "Bearer"},
	)

	try:
		payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
		user_id: str | None = payload.get("sub")
		if user_id is None:
			raise credentials_exception
	except JWTError as exc:
		raise credentials_exception from exc

	user = await users_collection().find_one({"_id": user_id})
	if user is None:
		raise credentials_exception

	user = serialize_mongo_document(user)
	if not user.get("is_active", False):
		raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")
	return user
