import time
from redis.asyncio import Redis

class AsyncSlidingWindowRateLimiter:
    def __init__(self, redis_client: Redis):
        self.redis = redis_client

    async def is_rate_limited(self, key: str, max_requests: int, window_seconds: int) -> bool:
        """
        Evaluates rate limits using an atomic Redis sliding window log.
        """
        now = time.time()
        clear_before = now - window_seconds
        redis_key = f"rate_limit:{key}"

        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.zremrangebyscore(redis_key, 0, clear_before)
            
            pipe.zadd(redis_key, {f"{now}-{time.time_ns()}": now})
            
            pipe.zcount(redis_key, clear_before, "+inf")
            
            pipe.expire(redis_key, window_seconds + 10)
            
            results = await pipe.execute()
            
            current_request_count = results[2]

        return current_request_count > max_requests
