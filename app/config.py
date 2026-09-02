import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    anthropic_api_key: str | None = os.environ.get("ANTHROPIC_API_KEY")
    model: str = os.environ.get("EXTRACTOR_MODEL", "claude-sonnet-4-6")


settings = Settings()
