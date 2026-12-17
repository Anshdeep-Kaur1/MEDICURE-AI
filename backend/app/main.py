from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models  # noqa: F401  (register tables)
from .config import settings
from .database import Base, engine
from .routers import assistant, auth, dashboard, graph, history, medicines, reminders, safety, scanner

API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)  # use Alembic migrations for real deployments
    yield


app = FastAPI(title="MEDIGUARD AI API", version="1.0.0",
              description="Explainable AI-powered medication safety & interaction assistant.",
              lifespan=lifespan)

app.add_middleware(CORSMiddleware, allow_origins=settings.CORS_ORIGINS, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

for r in (auth.router, dashboard.router, medicines.router, reminders.router, safety.router,
          graph.router, history.router, scanner.router, assistant.router):
    app.include_router(r, prefix=API_PREFIX)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
