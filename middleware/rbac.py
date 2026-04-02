from collections.abc import Callable

from fastapi import Depends, HTTPException, status

from schemas.common import UserRole
from utils.auth import get_current_user


# Allow role hierarchy checks with simple numeric rank.
ROLE_RANK = {
    UserRole.VIEWER.value: 1,
    UserRole.ANALYST.value: 2,
    UserRole.ADMIN.value: 3,
}


def require_min_role(minimum_role: UserRole) -> Callable:
    async def role_guard(current_user: dict = Depends(get_current_user)) -> dict:
        user_role = current_user.get("role", UserRole.VIEWER.value)
        if ROLE_RANK.get(user_role, 0) < ROLE_RANK[minimum_role.value]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {minimum_role.value}",
            )
        return current_user

    return role_guard
