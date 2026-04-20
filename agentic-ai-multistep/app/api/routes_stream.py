import asyncio
import json
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from app.queue.redis_streams import get_redis

router = APIRouter()

async def event_generator(request: Request, workflow_id: str):
    redis = await get_redis()
    last_id = "$"

    while True:
        if await request.is_disconnected():
            break

        messages = await redis.xread(
            streams={"stream:events": last_id},
            count=10,
            block=5000
        )

        if not messages:
            continue

        for _, entries in messages:
            for message_id, data in entries:
                last_id = message_id
                if data.get("workflow_id") == workflow_id:
                    event_type = data.get("event_type", "message")
                    body = data.get("data", "{}")
                    yield f"event: {event_type}\ndata: {body}\n\n"

        await asyncio.sleep(0.1)

@router.get("/stream/{workflow_id}")
async def stream_events(request: Request, workflow_id: str):
    return StreamingResponse(
        event_generator(request, workflow_id),
        media_type="text/event-stream"
    )