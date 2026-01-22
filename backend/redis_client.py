import os
from typing import Optional
import redis.asyncio as redis
from dotenv import load_dotenv

load_dotenv()


class RedisClient:
    def __init__(self):
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        self.client: Optional[redis.Redis] = None
        self._redis_url = redis_url

    async def connect(self):
        """Establish Redis connection"""
        self.client = await redis.from_url(
            self._redis_url,
            decode_responses=True
        )
        await self.client.ping()
        print(f"✅ Connected to Redis at {self._redis_url}")

    async def disconnect(self):
        """Close Redis connection"""
        if self.client:
            await self.client.close()
            print("❌ Disconnected from Redis")

    async def get(self, key: str) -> Optional[str]:
        """Get value by key"""
        if not self.client:
            raise RuntimeError("Redis client not connected")
        return await self.client.get(key)

    async def set(self, key: str, value: str, ex: Optional[int] = None):
        """Set value with optional expiration (seconds)"""
        if not self.client:
            raise RuntimeError("Redis client not connected")
        await self.client.set(key, value, ex=ex)

    async def delete(self, key: str):
        """Delete key"""
        if not self.client:
            raise RuntimeError("Redis client not connected")
        await self.client.delete(key)

    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        if not self.client:
            raise RuntimeError("Redis client not connected")
        return bool(await self.client.exists(key))


# Global instance
redis_client = RedisClient()
