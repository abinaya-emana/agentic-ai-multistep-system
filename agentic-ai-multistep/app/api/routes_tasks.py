from fastapi import APIRouter, HTTPException
from app.models.workflow import UserTaskRequest
from app.orchestrator.planner import build_plan
from app.orchestrator.state_manager import save_workflow_state, load_workflow_state
from app.orchestrator.scheduler import dispatch_ready_steps
from app.utils.ids import new_id
from app.queue.redis_streams import publish_event

router = APIRouter()


@router.post("/tasks")
async def create_task(request: UserTaskRequest):
    workflow_id = new_id("wf")
    steps = build_plan(request.task)

    workflow = {
        "workflow_id": workflow_id,
        "task": request.task,
        "status": "running",
        "steps": [step.model_dump() for step in steps],
        "final_output": None
    }

    await publish_event(
        "plan_created",
        workflow_id,
        {
            "steps": [step.model_dump() for step in steps]
        }
    )

    await save_workflow_state(workflow_id, workflow)
    await dispatch_ready_steps(workflow)

    return {"workflow_id": workflow_id, "status": "accepted"}


@router.get("/workflows/{workflow_id}")
async def get_workflow(workflow_id: str):
    workflow = await load_workflow_state(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow