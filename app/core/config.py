from pathlib import Path
from urllib.parse import quote_plus

from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class PostgresConfig(BaseModel):
    host: str
    port: int
    user: str
    password: str
    database: str

    echo: bool = False
    pool_pre_ping: bool = True

    pool_size: int = 5
    max_overflow: int = 10

    autoflush: bool = False
    expire_on_commit: bool = False

    naming_convention: dict[str, str] = {
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }

    @property
    def db_url(self) -> str:
        username = quote_plus(self.user)
        password = quote_plus(self.password)
        return (
            f"postgresql+asyncpg://{username}:{password}"
            f"@{self.host}:{self.port}/{self.database}"
        )


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(
            BASE_DIR / ".env.template",
            BASE_DIR / ".env"
        ),
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore",
    )

    postgres: PostgresConfig


settings = Settings()


