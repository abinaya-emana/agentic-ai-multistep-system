class BaseAgent:
    agent_type = "base"

    async def run(self, payload: dict, workflow: dict | None = None):
        raise NotImplementedError