from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class UserTaskRequest(BaseModel):
    task: str

class PlanStep(BaseModel):
    step_id: str
    agent_type: str
    description: str
    depends_on: List[str] = []
    payload: Dict[str, Any] = {}
    status: str = "pending"

class WorkflowState(BaseModel):
    workflow_id: str
    task: str
    status: str = "created"
    steps: List[PlanStep] = []
    final_output: Optional[str] = None