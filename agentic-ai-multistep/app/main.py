from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes_tasks import router as tasks_router
from app.api.routes_stream import router as stream_router
from app.queue.redis_streams import setup_streams
from app.utils.logger import setup_logging

logger = setup_logging()

app = FastAPI(title="Agentic AI Multi-Step System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    logger.info("Starting application and setting up Redis streams")
    await setup_streams()
    logger.info("Redis streams setup complete")

app.include_router(tasks_router, prefix="/api")
app.include_router(stream_router, prefix="/api")

@app.get("/")
async def root():
    return {"message": "Agentic AI system is running"}