from typing import Dict, Any
from pydantic import BaseModel

class AgentResult(BaseModel):
    workflow_id: str
    step_id: str
    agent_type: str
    status: str
    output: Dict[str, Any]