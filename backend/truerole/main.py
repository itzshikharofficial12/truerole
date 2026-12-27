"""FastAPI entry point. Each owner adds routes only inside their own api/ package."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from truerole.api.catalogue.routes import router as catalogue_router
from truerole.api.ops.routes import router as ops_router
from truerole.api.recs.routes import router as recs_router
from truerole.api.students.auth_routes import router as auth_router
from truerole.api.students.routes import router as students_router
from truerole.config import settings

app = FastAPI(title="TrueRole API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.web_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(ops_router, prefix="/ops", tags=["ops (Dev 1)"])
app.include_router(catalogue_router, prefix="/opportunities", tags=["catalogue (Dev 2)"])
app.include_router(recs_router, prefix="/recs", tags=["recommendations (Dev 2)"])
app.include_router(auth_router, prefix="/auth", tags=["sign-in (Dev 3)"])
app.include_router(students_router, prefix="/me", tags=["students (Dev 3)"])
