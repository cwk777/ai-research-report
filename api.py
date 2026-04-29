from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional
import asyncio

from orchestrator import ReportOrchestrator

app = FastAPI(
    title="AI智能研报生成系统",
    description="基于多Agent协作的自动化研报生成平台",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = ReportOrchestrator()


class ReportRequest(BaseModel):
    topic: str
    company: str
    industry: str
    report_type: str = "深度报告"
    use_feedback_loop: bool = True


class ReportResponse(BaseModel):
    workflow_id: str
    status: str
    duration: float
    report: Optional[Dict[str, Any]] = None
    review_result: Optional[Dict[str, Any]] = None
    steps: list = []
    logs: list = []


@app.get("/")
async def root():
    return {
        "service": "AI智能研报生成系统",
        "version": "1.0.0",
        "agents": ["ResearchAgent", "AnalysisAgent", "WritingAgent", "ReviewAgent"],
        "endpoints": {
            "generate_report": "POST /api/v1/generate",
            "health": "GET /health"
        }
    }


@app.get("/health")
async def health():
    return {"status": "healthy", "agents_ready": True}


@app.post("/api/v1/generate", response_model=ReportResponse)
async def generate_report(request: ReportRequest):
    try:
        inputs = {
            "topic": request.topic,
            "company": request.company,
            "industry": request.industry,
            "report_type": request.report_type
        }

        if request.use_feedback_loop:
            context = await orchestrator.run_with_feedback_loop(inputs)
        else:
            context = orchestrator.create_workflow(inputs)
            context = await orchestrator.execute_workflow(context)

        summary = orchestrator.get_workflow_summary(context)

        return ReportResponse(
            workflow_id=summary["workflow_id"],
            status=summary["status"],
            duration=summary["duration"],
            report=context.outputs.get("report", {}).get("data") if "report" in context.outputs else None,
            review_result=context.outputs.get("review_result", {}).get("data") if "review_result" in context.outputs else None,
            steps=summary["steps"],
            logs=summary["logs"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/agents")
async def list_agents():
    return {
        "agents": [
            {
                "name": agent.name,
                "description": agent.description,
                "status": agent.state.status.value
            }
            for agent in orchestrstrator.agents.values()
        ]
    }
