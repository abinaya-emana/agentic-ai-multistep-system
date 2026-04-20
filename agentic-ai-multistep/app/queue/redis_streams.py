import json
from redis.asyncio import Redis
from app.config import REDIS_URL, STREAM_MAXLEN

STREAMS = {
    "planner": "stream:planner",
    "retriever": "stream:retriever",
    "analyzer": "stream:analyzer",
    "writer": "stream:writer",
    "events": "stream:events",
    "dlq": "stream:dlq",
}

GROUPS = {
    "retriever": "group:retriever",
    "analyzer": "group:analyzer",
    "writer": "group:writer",
}

redis_client = Redis.from_url(REDIS_URL, decode_responses=True)


async def get_redis():
    return redis_client


async def ensure_group(stream_name: str, group_name: str):
    try:
        await redis_client.xgroup_create(stream_name, group_name, id="$", mkstream=True)
    except Exception as e:
        if "BUSYGROUP" not in str(e):
            raise


async def setup_streams():
    for agent, group in GROUPS.items():
        await ensure_group(STREAMS[agent], group)


async def publish_to_stream(stream_name: str, data: dict):
    payload = {
        k: json.dumps(v) if isinstance(v, (dict, list)) else str(v)
        for k, v in data.items()
    }
    return await redis_client.xadd(
        stream_name,
        payload,
        maxlen=STREAM_MAXLEN,
        approximate=True
    )


async def push_message(stream_name: str, data: dict):
    return await publish_to_stream(stream_name, data)


async def publish_event(event_type: str, workflow_id: str, data: dict):
    return await publish_to_stream(
        STREAMS["events"],
        {
            "event_type": event_type,
            "workflow_id": workflow_id,
            "data": data
        }
    )


async def read_group(stream_name: str, group_name: str, consumer_name: str, count: int = 5, block: int = 5000):
    return await redis_client.xreadgroup(
        group_name,
        consumer_name,
        {stream_name: ">"},
        count=count,
        block=block
    )


async def ack(stream_name: str, group_name: str, message_id: str):
    await redis_client.xack(stream_name, group_name, message_id)


async def add_to_dlq(original_stream: str, message_id: str, reason: str, payload: dict):
    await publish_to_stream(
        STREAMS["dlq"],
        {
            "original_stream": original_stream,
            "message_id": message_id,
            "reason": reason,
            "payload": payload,
        }
    )