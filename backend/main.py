from fastapi import FastAPI
from backend.core.config import settings

app = FastAPI()

@app.get("/")
def root():
    return {"app_name": settings.app_name, "debug": settings.debug}