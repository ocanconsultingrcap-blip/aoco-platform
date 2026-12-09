from fastapi import FastAPI

from app.api.routes import router as public_router
from app.api.routes_review import router as review_router
from app.db import Base, engine
from app import models  # noqa: F401 (enregistre les modeles)

app = FastAPI(
    title="AOCO API",
    version="0.1.0",
    description="Observatoire de la tracabilite organisationnelle - Afrique de l'Ouest",
)

app.include_router(public_router, prefix="/api")
app.include_router(review_router, prefix="/api")


@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)
