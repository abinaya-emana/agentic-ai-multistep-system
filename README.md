# Agentic AI Multi-Step System

An async multi-agent system that breaks a complex user task into smaller steps, assigns them to specialized agents, processes them through a queue-based pipeline, and streams progress back to the user in real time.

---

## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [How It Works](#how-it-works)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup and Run](#setup-and-run)
- [API Endpoints](#api-endpoints)
- [Demo Workflow](#demo-workflow)
- [Post-Mortem](#post-mortem)
- [Future Improvements](#future-improvements)
- [Repository Links](#repository-links)

---

## Overview

This project demonstrates an **agentic AI system** for multi-step task handling.

Instead of sending a user request to one single AI step, the system:
1. Accepts a complex task.
2. Breaks it into smaller steps.
3. Sends each step to a specialized agent.
4. Uses Redis Streams for async communication.
5. Streams live updates to the frontend.

The goal of the project is to show how multi-agent orchestration can be built in a transparent, explainable, and scalable way without relying on black-box frameworks.

---

## Features

- Task decomposition into multiple steps.
- Specialized agents for different roles.
- Async workflow execution.
- Redis Streams-based message queue.
- Real-time streaming of workflow progress.
- Retry and failure handling.
- Manual batching logic.
- Workflow state persistence in Redis.
- Swagger and ReDoc API documentation.

---

## Architecture

The system is built around four main ideas:

- **Planner**: Breaks a user task into steps.
- **Scheduler**: Checks dependencies and sends ready steps to queues.
- **Workers/Agents**: Execute retrieval, analysis, and writing.
- **Frontend Streaming**: Shows live task progress using SSE.

### Main Components

- **FastAPI API**
  - Accepts tasks.
  - Returns workflow IDs.
  - Exposes workflow and streaming endpoints.

- **Planner**
  - Converts one task into a step-based plan.

- **Retriever Agent**
  - Collects relevant items for the task.

- **Analyzer Agent**
  - Reads retrieved items and turns them into useful findings.

- **Writer Agent**
  - Produces the final polished answer.

- **Redis Streams**
  - Acts as the async message queue.

- **State Manager**
  - Stores workflow progress and results in Redis.

- **Retry Manager**
  - Handles retry logic when a step fails.

- **SSE Stream**
  - Streams step updates to the browser in real time.

---

## How It Works

1. User submits a task through the API.
2. The planner creates a workflow with multiple steps.
3. The workflow is stored in Redis.
4. The scheduler sends ready steps to the correct stream.
5. Each worker picks up its assigned step.
6. The worker updates the workflow state after finishing.
7. Events are streamed to the frontend.
8. The writer creates the final response.

This flow makes the system easy to follow and easy to demo.

---

## Tech Stack

- **Backend**: FastAPI
- **Async Runtime**: Python `asyncio`
- **Queue**: Redis Streams
- **State Storage**: Redis
- **Streaming**: Server-Sent Events (SSE)
- **Containerization**: Docker, Docker Compose
- **Language**: Python 3.13

---

## Setup and Run

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/agentic-ai-multistep-system.git
cd agentic-ai-multistep-system
```

### 2. Run with Docker
```bash
docker compose up --build
```

### 3. Open the app
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- API root: `http://localhost:8000/`

---

## API Endpoints

### `POST /api/tasks`
Creates a new workflow from a user task.

**Example body**
```json
{
  "task": "Compare PyTorch and TensorFlow for computer vision projects."
}
```

### `GET /api/workflows/{workflow_id}`
Returns the complete workflow state, including step status and final output.

### `GET /api/stream/{workflow_id}`
Streams live workflow events to the frontend.

---

## Demo Workflow

Use this sample task for your demo:

```text
Research three flood segmentation methods and write a final summary for a student audience.
```

Other good demo tasks:
- Compare PyTorch and TensorFlow for computer vision projects.
- Write a recruiter-friendly project report for an agentic AI system.
- Explain the trade-offs between Redis Streams and Kafka in simple terms.

---

## Post-Mortem

### What Worked Well
- Clear separation of agents.
- Easy-to-follow async pipeline.
- Real-time progress updates.
- Good demo visibility.

### Scaling Issue
The retry path can slow down workers if too many failures happen together.

### Design Decision I Would Change
I would move retry scheduling into a separate retry coordinator.

### Trade-Offs
- Redis Streams was simpler than Kafka.
- SSE was easier than WebSockets for one-way progress updates.
- Manual orchestration was more work, but it made the system easier to explain.

---

## Future Improvements

- Add smarter task routing.
- Improve fallback retrieval for unknown tasks.
- Support more dynamic task graphs.
- Add metrics and tracing.
- Improve retry handling.
- Add authentication and user-level workflow separation.

---

## Repository Links

- **GitHub Repo**: `https://github.com/abinaya-emana/agentic-ai-multistep-system`
- **System Design Doc**: https://drive.google.com/file/d/1xVCxYEtkUng8d4PHMS7hHKrM0A9szcSE/view?usp=sharing
- **Post-Mortem**: https://drive.google.com/file/d/1OXVVSaKbCRrnz5QAYXfGsaR6Gpmvgye_/view?usp=drive_link
  

---

## License

This project is for academic/demo purposes.
