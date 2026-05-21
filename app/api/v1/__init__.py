from fastapi import APIRouter
from app.api.v1.departments import router as departments_router

router = APIRouter(prefix="/v1")
router.include_router(departments_router)