from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PORT: int = 8000
    ENV: str = "development"
    JWT_SECRET: str = "4f68670df5ab31e8bcde769dfbf3553258db3a8f9fa41091b651030e461247ff"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    # Database URLs
    DATABASE_URL: str = "sqlite:///./civistas.db"
    POSTGRES_URL: str | None = None
    # Upload handling
    UPLOAD_DIR: str = "uploads"
    GCS_BUCKET: str | None = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
