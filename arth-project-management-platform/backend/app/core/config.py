from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "ARTH Project Management Platform"
    database_url: str = "postgresql+psycopg://arth:arth_password@db:5432/arth_db"
    secret_key: str = "CHANGE_THIS_DEVELOPMENT_SECRET_TO_A_LONG_RANDOM_VALUE"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_allowed_origins: str = "http://localhost:5173,http://localhost:3000"
    environment: str = "development"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
