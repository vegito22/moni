from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings for FastAPI server."""

    # Application
    app_version: str = "0.1.0"
    debug: bool = False

    # Server
    host: str = "0.0.0.0"
    port: int = 11444

    # Database
    database_url: str = ""

    log_level: str = "INFO"
    log_dir: str = "./logs"

    class Config:
        case_sensitive = False


settings = Settings()
