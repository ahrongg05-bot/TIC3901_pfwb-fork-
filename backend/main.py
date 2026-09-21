from fastapi import FastAPI
from backend.routers import transactions

app = FastAPI(title="iSave Backend")

app.include_router(transactions.router)