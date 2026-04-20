from app.models.workflow import PlanStep
from app.utils.ids import new_id

def build_plan(task: str):
    retrieve_id = new_id("step")
    analyze_id = new_id("step")
    write_id = new_id("step")

    steps = [
        PlanStep(
            step_id=retrieve_id,
            agent_type="retriever",
            description="Retrieve relevant information for the task",
            payload={"query": task},
            depends_on=[]
        ),
        PlanStep(
            step_id=analyze_id,
            agent_type="analyzer",
            description="Analyze retrieved information",
            payload={},
            depends_on=[retrieve_id]
        ),
        PlanStep(
            step_id=write_id,
            agent_type="writer",
            description="Write final response",
            payload={},
            depends_on=[analyze_id]
        )
    ]
    return steps