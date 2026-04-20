import asyncio
from app.queue.redis_streams import STREAMS, add_to_dlq, publish_event, publish_to_stream
from app.orchestrator.state_manager import load_workflow_state, save_workflow_state

MAX_RETRIES = 2
BACKOFF_SECONDS = 2


async def retry_or_fail(agent_type: str, payload: dict, error: str):
    workflow_id = payload.get("workflow_id")
    step_id = payload.get("step_id")
    retry_count = int(payload.get("retry_count", 0))

    if not workflow_id or not step_id:
        return

    workflow = await load_workflow_state(workflow_id)
    if not workflow:
        return

    for step in workflow["steps"]:
        if step["step_id"] == step_id:
            step["last_error"] = error
            step["retry_count"] = retry_count
            step["status"] = "retrying" if retry_count < MAX_RETRIES else "failed"

    if retry_count < MAX_RETRIES:
        payload["retry_count"] = retry_count + 1

        await save_workflow_state(workflow_id, workflow)

        await publish_event(
            "step_retrying",
            workflow_id,
            {
                "step_id": step_id,
                "agent": agent_type,
                "retry_count": retry_count + 1,
                "error": error,
            }
        )

        await asyncio.sleep(BACKOFF_SECONDS * (2 ** retry_count))

        target_stream = STREAMS[agent_type]
        await publish_to_stream(target_stream, payload)
        return

    workflow["status"] = "failed"
    await save_workflow_state(workflow_id, workflow)

    await publish_event(
        "step_failed",
        workflow_id,
        {
            "step_id": step_id,
            "agent": agent_type,
            "error": error,
            "retry_count": retry_count,
        }
    )

    await add_to_dlq(
        original_stream=STREAMS[agent_type],
        message_id=step_id,
        reason=error,
        payload=payload,
    )