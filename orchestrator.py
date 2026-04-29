import asyncio
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import time
import traceback

from agents import (
    BaseAgent, AgentStatus,
    ResearchAgent, AnalysisAgent, WritingAgent, ReviewAgent
)


class WorkflowStage(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"


@dataclass
class WorkflowStep:
    step_id: str
    name: str
    agent: BaseAgent
    input_transform: Callable[[Dict[str, Any]], Dict[str, Any]]
    output_key: str
    dependencies: List[str] = field(default_factory=list)
    status: WorkflowStage = WorkflowStage.PENDING
    result: Any = None
    error: Optional[str] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    retry_count: int = 0
    max_retries: int = 2

    @property
    def duration(self) -> float:
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return 0.0


@dataclass
class WorkflowContext:
    workflow_id: str
    inputs: Dict[str, Any] = field(default_factory=dict)
    outputs: Dict[str, Any] = field(default_factory=dict)
    steps: Dict[str, WorkflowStep] = field(default_factory=dict)
    execution_order: List[str] = field(default_factory=list)
    global_status: WorkflowStage = WorkflowStage.PENDING
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    logs: List[str] = field(default_factory=list)

    def log(self, message: str):
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.logs.append(log_entry)
        print(log_entry)

    @property
    def total_duration(self) -> float:
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return 0.0


class ReportOrchestrator:
    def __init__(self):
        self.agents = {
            "research": ResearchAgent(),
            "analysis": AnalysisAgent(),
            "writing": WritingAgent(),
            "review": ReviewAgent()
        }
        self._setup_agent_communication()

    def _setup_agent_communication(self):
        research = self.agents["research"]
        analysis = self.agents["analysis"]
        writing = self.agents["writing"]
        review = self.agents["review"]

        research.subscribe(analysis)
        research.subscribe(writing)
        analysis.subscribe(writing)
        analysis.subscribe(review)
        writing.subscribe(review)

    def create_workflow(self, inputs: Dict[str, Any]) -> WorkflowContext:
        workflow_id = f"wf_{int(time.time())}"
        context = WorkflowContext(workflow_id=workflow_id, inputs=inputs)

        step_research = WorkflowStep(
            step_id="step_1",
            name="数据研究",
            agent=self.agents["research"],
            input_transform=lambda ctx: {
                "topic": ctx.inputs.get("topic"),
                "industry": ctx.inputs.get("industry"),
                "company": ctx.inputs.get("company")
            },
            output_key="research_data",
            dependencies=[]
        )

        step_analysis = WorkflowStep(
            step_id="step_2",
            name="深度分析",
            agent=self.agents["analysis"],
            input_transform=lambda ctx: {
                "research_data": ctx.outputs.get("research_data", {}).get("data", {})
            },
            output_key="analysis_data",
            dependencies=["step_1"]
        )

        step_writing = WorkflowStep(
            step_id="step_3",
            name="研报撰写",
            agent=self.agents["writing"],
            input_transform=lambda ctx: {
                "research_data": ctx.outputs.get("research_data", {}).get("data", {}),
                "analysis_data": ctx.outputs.get("analysis_data", {}).get("data", {}),
                "report_type": ctx.inputs.get("report_type", "深度报告")
            },
            output_key="report",
            dependencies=["step_1", "step_2"]
        )

        step_review = WorkflowStep(
            step_id="step_4",
            name="质量审核",
            agent=self.agents["review"],
            input_transform=lambda ctx: {
                "report": ctx.outputs.get("report", {}).get("data", {}),
                "research_data": ctx.outputs.get("research_data", {}).get("data", {}),
                "analysis_data": ctx.outputs.get("analysis_data", {}).get("data", {})
            },
            output_key="review_result",
            dependencies=["step_3"]
        )

        context.steps = {
            "step_1": step_research,
            "step_2": step_analysis,
            "step_3": step_writing,
            "step_4": step_review
        }
        context.execution_order = ["step_1", "step_2", "step_3", "step_4"]

        return context

    async def execute_workflow(self, context: WorkflowContext) -> WorkflowContext:
        context.start_time = time.time()
        context.global_status = WorkflowStage.RUNNING
        context.log(f"工作流 {context.workflow_id} 开始执行")
        context.log(f"输入参数: 主题={context.inputs.get('topic')}, 公司={context.inputs.get('company')}")

        try:
            for step_id in context.execution_order:
                step = context.steps[step_id]
                await self._execute_step(context, step)

                if step.status == WorkflowStage.FAILED:
                    context.global_status = WorkflowStage.FAILED
                    context.log(f"工作流执行失败于步骤: {step.name}")
                    break

            if context.global_status != WorkflowStage.FAILED:
                context.global_status = WorkflowStage.COMPLETED
                context.log("工作流执行成功")

        except Exception as e:
            context.global_status = WorkflowStage.FAILED
            context.log(f"工作流异常: {str(e)}")
            context.log(traceback.format_exc())

        context.end_time = time.time()
        context.log(f"工作流总耗时: {context.total_duration:.2f}秒")
        return context

    async def _execute_step(self, context: WorkflowContext, step: WorkflowStep):
        step.status = WorkflowStage.RUNNING
        step.start_time = time.time()
        context.log(f"开始执行步骤: {step.name} (Agent: {step.agent.name})")

        try:
            while step.retry_count <= step.max_retries:
                try:
                    input_data = step.input_transform(context)
                    result = await step.agent.process(input_data)

                    step.result = result
                    step.status = WorkflowStage.COMPLETED
                    context.outputs[step.output_key] = result

                    await self._broadcast_step_completion(context, step, result)
                    break

                except Exception as e:
                    step.retry_count += 1
                    if step.retry_count > step.max_retries:
                        raise
                    step.status = WorkflowStage.RETRYING
                    context.log(f"步骤 {step.name} 失败，第{step.retry_count}次重试...")
                    await asyncio.sleep(1)

        except Exception as e:
            step.status = WorkflowStage.FAILED
            step.error = str(e)
            context.log(f"步骤 {step.name} 最终失败: {str(e)}")

        step.end_time = time.time()
        context.log(f"步骤 {step.name} 完成，耗时: {step.duration:.2f}秒")

    async def _broadcast_step_completion(self, context: WorkflowContext, step: WorkflowStep, result: Dict[str, Any]):
        message_content = {
            "workflow_id": context.workflow_id,
            "step_id": step.step_id,
            "step_name": step.name,
            "status": step.status.value,
            "output_key": step.output_key,
            "summary": f"步骤 {step.name} 已完成"
        }
        step.agent.broadcast(message_content, message_type="step_completed")

    def get_workflow_summary(self, context: WorkflowContext) -> Dict[str, Any]:
        return {
            "workflow_id": context.workflow_id,
            "status": context.global_status.value,
            "duration": context.total_duration,
            "inputs": context.inputs,
            "steps": [
                {
                    "step_id": s.step_id,
                    "name": s.name,
                    "agent": s.agent.name,
                    "status": s.status.value,
                    "duration": s.duration,
                    "retry_count": s.retry_count,
                    "error": s.error
                }
                for s in context.steps.values()
            ],
            "outputs": {
                k: "完成" if v else "未生成"
                for k, v in context.outputs.items()
            },
            "logs": context.logs
        }

    async def run_with_feedback_loop(self, inputs: Dict[str, Any], max_iterations: int = 3) -> WorkflowContext:
        context = self.create_workflow(inputs)

        for iteration in range(max_iterations):
            context.log(f"\n{'='*50}")
            context.log(f"开始第 {iteration + 1}/{max_iterations} 轮生成")
            context.log(f"{'='*50}")

            context = await self.execute_workflow(context)

            if context.global_status == WorkflowStage.FAILED:
                break

            review_result = context.outputs.get("review_result", {}).get("data", {})
            if review_result.get("passed", False):
                context.log("审核通过，无需修改")
                break
            else:
                revisions = review_result.get("revisions_needed", [])
                if revisions:
                    context.log(f"审核未通过，需修改项: {len(revisions)}")
                    for rev in revisions:
                        context.log(f"  - {rev}")

                    if iteration < max_iterations - 1:
                        context.log("触发反馈循环，重新执行写作步骤...")
                        writing_step = context.steps["step_3"]
                        writing_step.status = WorkflowStage.PENDING
                        writing_step.retry_count = 0
                        writing_step.result = None

                        review_step = context.steps["step_4"]
                        review_step.status = WorkflowStage.PENDING
                        review_step.retry_count = 0
                        review_step.result = None

                        context.outputs.pop("report", None)
                        context.outputs.pop("review_result", None)
                else:
                    break

        return context
