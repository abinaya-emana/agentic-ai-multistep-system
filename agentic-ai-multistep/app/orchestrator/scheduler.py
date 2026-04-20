from app.queue.redis_streams import STREAMS, publish_event, publish_to_stream


def step_to_stream(agent_type: str) -> str:
    if agent_type == "retriever":
        return STREAMS["retriever"]
    if agent_type == "analyzer":
        return STREAMS["analyzer"]
    if agent_type == "writer":
        return STREAMS["writer"]
    raise ValueError(f"Unknown agent type: {agent_type}")


def step_lookup(workflow: dict):
    return {step["step_id"]: step for step in workflow["steps"]}


async def dispatch_ready_steps(workflow: dict):
    workflow_id = workflow["workflow_id"]
    steps_by_id = step_lookup(workflow)

    for step in workflow["steps"]:
        if step.get("status") != "pending":
            continue

        depends_on = step.get("depends_on", [])
        dependency_ok = True

        for dep_id in depends_on:
            dep_step = steps_by_id.get(dep_id)
            if not dep_step or dep_step.get("status") != "completed":
                dependency_ok = False
                break

        if not dependency_ok:
            continue

        agent_type = step.get("agent_type")
        if not agent_type:
            raise ValueError(f"Step missing agent_type: {step}")

        stream_name = step_to_stream(agent_type)

        payload = {
            "workflow_id": workflow_id,
            "step_id": step["step_id"],
            "agent": agent_type,
            "task": workflow["task"],
            "step_name": step.get("description", ""),
            "retry_count": step.get("retry_count", 0),
        }

        step["status"] = "queued"

        await publish_to_stream(stream_name, payload)
        await publish_event(
            "step_queued",
            workflow_id,
            {
                "step_id": step["step_id"],
                "agent": agent_type,
                "stream": stream_name,
                "description": step.get("description", "")
            }
        )