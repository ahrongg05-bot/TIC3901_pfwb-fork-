from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "iSave Backend"
    debug: bool = False
    database_url: str = ( "mysql+pymysql://"
    "user:password@localhost:3306/isave_db" )   # placeholder for real db
    secret_key: str = "changeme"                # fallback, never used once .env exists

    class Config:
        env_file = ".env"


settings = Settings()