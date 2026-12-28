import os

from dotenv import load_dotenv

load_dotenv()

# Ориентировочные цены за 1 млн токенов, актуальны на момент написания.
# Уточняй перед реальным использованием на https://docs.claude.com — цены могут меняться.
PRICING_PER_MILLION_TOKENS = {
    "claude-haiku-4-5-20251001": {"input": 1.0, "output": 5.0},
    "claude-sonnet-4-6": {"input": 3.0, "output": 15.0},
}

DEFAULT_PRICING = {"input": 3.0, "output": 15.0}


class Settings:
    anthropic_api_key: str | None = os.environ.get("ANTHROPIC_API_KEY")


settings = Settings()
