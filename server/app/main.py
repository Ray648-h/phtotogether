from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine
from app.models.base import Base


@asynccontextmanager
async def lifespan(_app: FastAPI):
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    settings.upload_root.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="PhotoTogether",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


from app.api.router import api_router

app.include_router(api_router)


@app.get("/health")
def health():
    return {"status": "ok"}
