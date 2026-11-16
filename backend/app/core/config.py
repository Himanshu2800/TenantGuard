from pathlib import Path
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
PROJECT_ROOT = Path(__file__).resolve().parents[3]
class Settings(BaseSettings):
    tenant_id: str
    client_id: str
    client_secret: SecretStr
    database_url: str = "sqlite:///./tenantguard.db"
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf8",
        case_sensitive=False,
        extra="ignore"
    )
settings = Settings()
