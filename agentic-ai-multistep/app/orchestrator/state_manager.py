import json
from app.queue.redis_streams import get_redis

async def save_workflow_state(workflow_id: str, state: dict):
    redis = await get_redis()
    await redis.hset(f"workflow:{workflow_id}", mapping={
        "data": json.dumps(state)
    })

async def load_workflow_state(workflow_id: str):
    redis = await get_redis()
    data = await redis.hget(f"workflow:{workflow_id}", "data")
    return json.loads(data) if data else None