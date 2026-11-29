import os
from pathlib import Path
from dotenv import load_dotenv

# Загрузка переменных окружения из .env
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

DEFAULT_SLIDES_COUNT: int = int(os.getenv("DEFAULT_SLIDES_COUNT", "5"))
DEFAULT_LANGUAGE: str = os.getenv("DEFAULT_LANGUAGE", "ru")

# Директория для временных презентаций
OUTPUT_DIR: Path = BASE_DIR / "generated_presentations"
OUTPUT_DIR.mkdir(exist_ok=True)
