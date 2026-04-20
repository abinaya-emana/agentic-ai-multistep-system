from typing import Dict, Any, List
from pydantic import BaseModel

class TaskMessage(BaseModel):
    workflow_id: str
    step_id: str
    agent_type: str
    payload: Dict[str, Any]
    depends_on: List[str] = []
    attempt: int = 1
    max_retries: int = 3
    status: str = "queued"