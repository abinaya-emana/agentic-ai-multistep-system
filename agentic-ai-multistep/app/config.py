import os
from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT = int(os.getenv("APP_PORT", "8000"))
STREAM_MAXLEN = int(os.getenv("STREAM_MAXLEN", "1000"))
RETRY_LIMIT = int(os.getenv("RETRY_LIMIT", "3"))
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "5"))