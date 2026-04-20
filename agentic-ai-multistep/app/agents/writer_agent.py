import asyncio
from app.agents.base_agent import BaseAgent


class WriterAgent(BaseAgent):
    agent_type = "writer"

    async def run(self, payload: dict, workflow: dict | None = None):
        await asyncio.sleep(1)

        task = (workflow or {}).get("task", "")
        analyzed = []
        summary = ""

        for step in (workflow or {}).get("steps", []):
            if step.get("agent_type") == "analyzer":
                analyzed = step.get("result", {}).get("findings", [])
                summary = step.get("result", {}).get("summary", "")
                break

        lines = [
            "Final response:",
            "",
            f"Task: {task}",
            "",
            f"Summary: {summary}",
            "",
            "Key findings:"
        ]

        for i, item in enumerate(analyzed[:5], 1):
            lines.append(
                f"{i}. {item.get('source_item')} -> {item.get('insight')} (confidence: {item.get('confidence')})"
            )

        return {
            "final_text": "\n".join(lines)
        }