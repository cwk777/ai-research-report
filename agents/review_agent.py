import asyncio
from typing import Dict, Any, List
from .base import BaseAgent, AgentStatus


class ReviewAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="ReviewAgent",
            description="负责审核研报质量，检查数据一致性、逻辑完整性和合规性"
        )
        self.quality_standards = {
            "completeness": 0.9,
            "accuracy": 0.85,
            "consistency": 0.9,
            "compliance": 0.95
        }

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        self.update_state(AgentStatus.RUNNING)
        report = input_data.get("report", {})
        research_data = input_data.get("research_data", {})
        analysis_data = input_data.get("analysis_data", {})

        print(f"[ReviewAgent] 开始审核研报...")

        review_tasks = [
            self._check_completeness(report),
            self._check_consistency(report, research_data, analysis_data),
            self._check_compliance(report),
            self._check_quality(report)
        ]

        results = await asyncio.gather(*review_tasks)

        review_result = {
            "completeness_check": results[0],
            "consistency_check": results[1],
            "compliance_check": results[2],
            "quality_check": results[3],
            "overall_score": sum(r["score"] for r in results) / len(results),
            "passed": all(r["passed"] for r in results),
            "revisions_needed": []
        }

        for r in results:
            if r.get("suggestions"):
                review_result["revisions_needed"].extend(r["suggestions"])

        self.add_to_memory("review_result", review_result)
        self.update_state(AgentStatus.COMPLETED, outputs=[review_result])

        status = "通过" if review_result["passed"] else "需修改"
        print(f"[ReviewAgent] 审核完成，总分: {review_result['overall_score']:.2f}, 状态: {status}")
        return {"status": "success", "data": review_result, "agent": self.name}

    async def _check_completeness(self, report: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(0.2)
        required_sections = ["封面", "投资摘要", "行业分析", "公司分析", "财务分析", "估值分析", "风险分析", "投资建议"]
        sections = [s.get("title", "") for s in report.get("sections", [])]

        missing = [s for s in required_sections if s not in sections]
        score = 1.0 - (len(missing) * 0.1)

        return {
            "check": "完整性检查",
            "score": max(score, 0),
            "passed": len(missing) == 0,
            "details": f"已包含{len(sections)}/{len(required_sections)}个必要章节",
            "missing_sections": missing,
            "suggestions": [f"缺少章节: {m}" for m in missing] if missing else []
        }

    async def _check_consistency(self, report: Dict, research: Dict, analysis: Dict) -> Dict[str, Any]:
        await asyncio.sleep(0.2)
        issues = []

        report_text = " ".join([s.get("content", "") for s in report.get("sections", [])])

        company_name = research.get("company", "")
        if company_name and company_name not in report_text:
            issues.append(f"报告正文中未找到公司名称: {company_name}")

        industry = research.get("industry", "")
        if industry and industry not in report_text:
            issues.append(f"报告正文中未找到行业名称: {industry}")

        financial = analysis.get("financial_analysis", {})
        revenue = financial.get("key_metrics", {}).get("营收", "")
        if revenue and revenue not in report_text:
            issues.append(f"营收数据不一致或未找到: {revenue}")

        score = 1.0 - (len(issues) * 0.15)
        return {
            "check": "一致性检查",
            "score": max(score, 0),
            "passed": len(issues) == 0,
            "details": f"发现{len(issues)}处一致性问题",
            "issues": issues,
            "suggestions": issues
        }

    async def _check_compliance(self, report: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(0.2)
        report_text = " ".join([s.get("content", "") for s in report.get("sections", [])])

        required_disclaimers = ["免责声明", "不构成具体投资建议", "风险"]
        missing_disclaimers = [d for d in required_disclaimers if d not in report_text]

        prohibited_content = ["保证收益", "稳赚", "内幕消息", "包赚不赔"]
        found_prohibited = [p for p in prohibited_content if p in report_text]

        score = 1.0
        suggestions = []

        if missing_disclaimers:
            score -= len(missing_disclaimers) * 0.1
            suggestions.extend([f"缺少必要声明: {d}" for d in missing_disclaimers])

        if found_prohibited:
            score -= len(found_prohibited) * 0.2
            suggestions.extend([f"发现违规用语: {p}" for p in found_prohibited])

        return {
            "check": "合规性检查",
            "score": max(score, 0),
            "passed": len(missing_disclaimers) == 0 and len(found_prohibited) == 0,
            "details": f"合规检查完成，发现{len(missing_disclaimers)}处缺失声明，{len(found_prohibited)}处违规用语",
            "missing_disclaimers": missing_disclaimers,
            "prohibited_content": found_prohibited,
            "suggestions": suggestions
        }

    async def _check_quality(self, report: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(0.2)
        sections = report.get("sections", [])

        total_length = sum(len(s.get("content", "")) for s in sections)
        avg_length = total_length / len(sections) if sections else 0

        suggestions = []
        if total_length < 2000:
            suggestions.append("报告总字数偏少，建议补充更多分析内容")
        if avg_length < 200:
            suggestions.append("部分章节内容过短，建议深化分析")

        score = min(1.0, total_length / 5000)

        return {
            "check": "质量检查",
            "score": score,
            "passed": score >= 0.6,
            "details": f"报告总字数: {total_length}, 平均每章: {avg_length:.0f}字",
            "total_length": total_length,
            "avg_section_length": avg_length,
            "suggestions": suggestions
        }
