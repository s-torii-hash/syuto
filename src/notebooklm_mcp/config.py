from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    session_file: str = Field(
        default="~/.notebooklm_session.json",
        description="Path to persist browser session cookies",
    )
    headless: bool = Field(
        default=True,
        description="Run browser in headless mode",
    )
    timeout_ms: int = Field(
        default=30000,
        description="Default browser operation timeout in milliseconds",
    )
    notebooklm_url: str = Field(
        default="https://notebooklm.google.com",
    )

    model_config = {"env_prefix": "NOTEBOOKLM_", "env_file": ".env"}


settings = Settings()
