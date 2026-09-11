from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "iSave Backend"
    debug: bool = False
    database_url: str = "sqlite:///./test.db"   # placeholder for real db
    secret_key: str = "changeme"                # fallback, never used once .env exists

    class Config:
        env_file = ".env"


settings = Settings()