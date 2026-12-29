from fastapi import APIRouter

from src.users.routers.public import (
    router as public_router,
)
from src.users.routers.staff_member import (
    router as system_admin_router,
)
from src.users.routers.system_admin import (
    router as staff_member_router,
)

router = APIRouter()

router.include_router(system_admin_router)
router.include_router(staff_member_router)
router.include_router(public_router)
