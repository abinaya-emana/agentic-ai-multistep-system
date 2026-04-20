import asyncio
import json
import logging
from app.queue.redis_streams import read_group, ack, GROUPS, STREAMS, publish_event
from app.agents.writer_agent import WriterAgent
from app.orchestrator.state_manager import load_workflow_state, save_workflow_state
from app.orchestrator.retry_manager import retry_or_fail

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("writer_worker")

agent = WriterAgent()


def normalize_dict(data: dict) -> dict:
    normalized = {}
    for k, v in data.items():
        if isinstance(k, bytes):
            k = k.decode()
        if isinstance(v, bytes):
            v = v.decode()
        normalized[k] = v
    return normalized


def parse_payload(data: dict) -> dict:
    data = normalize_dict(data)

    if "payload" in data and isinstance(data["payload"], str):
        try:
            nested = json.loads(data["payload"])
            if isinstance(nested, dict):
                for k, v in nested.items():
                    data.setdefault(k, v)
        except json.JSONDecodeError:
            pass

    return data


async def process():
    consumer_name = "writer-worker-1"
    logger.info("Writer worker started")

    while True:
        messages = await read_group(STREAMS["writer"], GROUPS["writer"], consumer_name)
        if not messages:
            await asyncio.sleep(0.5)
            continue

        for _, entries in messages:
            for message_id, raw_data in entries:
                data = parse_payload(raw_data)

                try:
                    workflow_id = data.get("workflow_id")
                    step_id = data.get("step_id")

                    if not workflow_id or not step_id:
                        logger.error(f"Invalid writer message schema: {data}")
                        await ack(STREAMS["writer"], GROUPS["writer"], message_id)
                        continue

                    workflow = await load_workflow_state(workflow_id)
                    if not workflow:
                        logger.error(f"Workflow not found: {workflow_id}")
                        await ack(STREAMS["writer"], GROUPS["writer"], message_id)
                        continue

                    await publish_event(
                        "step_started",
                        workflow_id,
                        {"step_id": step_id, "agent": "writer"}
                    )

                    result = await agent.run(data, workflow)

                    for step in workflow["steps"]:
                        if step["step_id"] == step_id:
                            step["status"] = "completed"
                            step["result"] = result

                    workflow["status"] = "completed"
                    workflow["final_output"] = result["final_text"]

                    await save_workflow_state(workflow_id, workflow)
                    await ack(STREAMS["writer"], GROUPS["writer"], message_id)

                    await publish_event(
                        "step_completed",
                        workflow_id,
                        {"step_id": step_id, "agent": "writer", "result": result}
                    )
                    await publish_event(
                        "partial_text",
                        workflow_id,
                        {"text": result["final_text"]}
                    )
                    await publish_event(
                        "workflow_done",
                        workflow_id,
                        {"final_output": result["final_text"]}
                    )

                except Exception as e:
                    logger.exception(f"Writer worker failed: {e}")
                    payload = dict(data)
                    if "retry_count" not in payload:
                        payload["retry_count"] = 0
                    await retry_or_fail("writer", payload, str(e))
                    await ack(STREAMS["writer"], GROUPS["writer"], message_id)


if __name__ == "__main__":
    asyncio.run(process())