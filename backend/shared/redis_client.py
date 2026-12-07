# both the Gateway and Auth Service share the same Redis connection.
# instead of just storing in cookies we are also going to use redis to store login information.

import os
from dotenv import load_dotenv
import redis.asyncio as redis

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

# decode_responses=True ensures Redis returns Python strings instead of raw bytes
redis_client = redis.from_url(REDIS_URL, decode_responses=True)
