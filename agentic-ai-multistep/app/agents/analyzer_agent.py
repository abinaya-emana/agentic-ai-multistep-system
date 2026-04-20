import asyncio
from app.agents.base_agent import BaseAgent


class AnalyzerAgent(BaseAgent):
    agent_type = "analyzer"

    async def run(self, payload: dict, workflow: dict | None = None):
        await asyncio.sleep(2)

        task = (workflow or {}).get("task", "")
        task_l = task.lower()

        retrieved = []
        for step in (workflow or {}).get("steps", []):
            if step.get("agent_type") == "retriever":
                retrieved = step.get("result", {}).get("retrieved_items", [])
                break

        findings = []
        for item in retrieved:
            item_text = str(item)

            if any(k in task_l for k in ["pytorch", "tensorflow", "computer vision", "cv"]):
                insight = f"{item_text} gives a useful angle for comparing the two frameworks in computer vision."
                confidence = "high"
            elif any(k in task_l for k in ["flood", "segmentation", "flood mapping", "flood detection"]):
                insight = f"{item_text} is a valid flood segmentation method that can be compared in a student summary."
                confidence = "high"
            elif any(k in task_l for k in ["agentic", "system design", "architecture", "report", "post-mortem"]):
                insight = f"{item_text} is relevant to the system design and helps explain the architecture."
                confidence = "high"
            else:
                insight = f"{item_text} helps break the task into smaller parts and supports the final answer."
                confidence = "medium"

            findings.append({
                "source_item": item_text,
                "insight": insight,
                "confidence": confidence
            })

        summary = f"Analyzed {len(retrieved)} retrieved items for task-specific relevance."

        return {
            "findings": findings,
            "summary": summary,
            "total_items": len(retrieved),
            "task_used": task
        }