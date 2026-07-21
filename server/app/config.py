from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8"
    )

    database_url: str = "sqlite:///./data/photo.db"
    storage_backend: str = "local"
    upload_root: Path = Path("./data/storage")
    max_upload_size_mb: int = 50
    upload_token_ttl_seconds: int = 600

    cos_secret_id: str = ""
    cos_secret_key: str = ""
    cos_region: str = ""
    cos_bucket: str = ""

    host: str = "0.0.0.0"
    port: int = 8000

    preview_max_width: int = 800
    preview_max_height: int = 800


settings = Settings()
