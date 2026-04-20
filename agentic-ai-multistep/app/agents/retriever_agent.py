import asyncio
import json
from app.agents.base_agent import BaseAgent
from app.orchestrator.batching import batch_items


class RetrieverAgent(BaseAgent):
    agent_type = "retriever"

    def _get_query(self, payload: dict) -> str:
        raw_payload = payload.get("payload", {})
        if isinstance(raw_payload, str):
            try:
                raw_payload = json.loads(raw_payload)
            except Exception:
                raw_payload = {"query": raw_payload}
        return str(raw_payload.get("query", "")).strip()

    def _decompose(self, query: str):
        q = query.lower()

        if any(k in q for k in ["pytorch", "tensorflow", "computer vision", "cv"]):
            return [
                f"PyTorch dynamic graphs for: {query}",
                f"TensorFlow deployment and serving for: {query}",
                f"TorchVision support for segmentation/detection for: {query}",
                f"TensorFlow Lite edge deployment for: {query}",
            ]

        if any(k in q for k in ["flood", "segmentation", "flood mapping", "flood detection"]):
            return [
                f"U-Net for flood segmentation: {query}",
                f"Attention U-Net for flood segmentation: {query}",
                f"SegNet for flood segmentation: {query}",
                f"Transformer-based segmentation for flood mapping: {query}",
            ]

        if any(k in q for k in ["agentic", "system design", "architecture", "report", "post-mortem"]):
            return [
                f"Planning and decomposition for: {query}",
                f"Agent boundaries and orchestration for: {query}",
                f"Async queues and streaming for: {query}",
                f"Retries and failure handling for: {query}",
            ]

        base = query if query else "the task"
        return [
            f"What is the main goal of {base}?",
            f"What steps are needed to complete {base}?",
            f"What are the key constraints or trade-offs in {base}?",
            f"What final summary or answer should be produced for {base}?",
        ]

    async def run(self, payload: dict, workflow: dict | None = None):
        await asyncio.sleep(1)

        query = self._get_query(payload)
        candidates = self._decompose(query)

        batches = batch_items(candidates, batch_size=2)
        retrieved = []

        for batch in batches:
            await asyncio.sleep(1)
            retrieved.extend(batch)

        return {
            "retrieved_items": retrieved[:3],
            "batch_count": len(batches),
            "query_used": query
        }