from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import transactions

app = FastAPI(title="iSave Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(transactions.router)