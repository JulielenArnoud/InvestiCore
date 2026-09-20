"""Ponto de entrada da API do InvestiCore."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.interface.api.routers.dossies import router as dossies_router
from app.interface.api.routers.investigated_entities import (
    router as investigated_entities_router,
)
from app.interface.api.routers.investigation_requests import router as investigation_requests_router
from app.interface.api.routers.tasks import router as tasks_router

app = FastAPI(
    title="InvestiCore API",
    description="API do Sistema de Agência de Investigação/Detetives.",
    version="0.1.0",
)

# Libera o front (Vite, rodando em localhost) para chamar a API durante
# o desenvolvimento. Em produção, restrinja para o domínio real do front.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(investigation_requests_router)
app.include_router(dossies_router)
app.include_router(investigated_entities_router)
app.include_router(tasks_router)


@app.get("/", tags=["Status"])
def root() -> dict[str, str]:
    return {"status": "ok"}