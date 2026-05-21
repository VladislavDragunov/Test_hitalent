from fastapi import FastAPI

from app.api import router as departments_router_v1
from app.core.logging import setup_logging

setup_logging()


app = FastAPI(
    title="API организационной структуры",
)

app.include_router(departments_router_v1)
