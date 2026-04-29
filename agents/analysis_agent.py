import asyncio
from typing import Dict, Any, List
from .base import BaseAgent, AgentStatus


class AnalysisAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="AnalysisAgent",
            description="负责对研究数据进行深度分析，包括财务分析、竞争分析、风险评估"
        )

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        self.update_state(AgentStatus.RUNNING)
        research_data = input_data.get("research_data", {})

        print(f"[AnalysisAgent] 开始深度分析...")

        analysis_result = {
            "financial_analysis": await self._financial_analysis(research_data),
            "competitive_analysis": await self._competitive_analysis(research_data),
            "risk_assessment": await self._risk_assessment(research_data),
            "valuation_analysis": await self._valuation_analysis(research_data),
            "investment_thesis": await self._generate_investment_thesis(research_data),
            "swot": await self._swot_analysis(research_data)
        }

        self.add_to_memory("analysis_result", analysis_result)
        self.update_state(AgentStatus.COMPLETED, outputs=[analysis_result])

        print(f"[AnalysisAgent] 分析完成")
        return {"status": "success", "data": analysis_result, "agent": self.name}

    async def _financial_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(0.4)
        return {
            "revenue_growth": "过去3年CAGR 22%，增长稳健",
            "profitability": "毛利率35%，净利率12%，处于行业中上水平",
            "cash_flow": "经营现金流连续为正，2024年达15亿元",
            "balance_sheet": "资产负债率45%，财务结构健康",
            "roe_roa": "ROE 18%，ROA 10%，资本回报优秀",
            "key_metrics": {
                "营收": "120亿元",
                "净利润": "14.4亿元",
                "每股收益": "2.88元",
                "每股净资产": "16元"
            }
        }

    async def _competitive_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(0.3)
        competitors = data.get("competitors", [])
        return {
            "market_position": "行业第三，市占率18%",
            "competitive_advantages": [
                "技术研发投入占营收8%，高于行业平均5%",
                "拥有核心专利200+项",
                "客户粘性高，复购率85%"
            ],
            "competitive_disadvantages": [
                "规模小于前两名竞争对手",
                "海外市场拓展较慢"
            ],
            "competitor_comparison": competitors,
            "moat_assessment": "中等护城河：技术+品牌+渠道"
        }

    async def _risk_assessment(self, data: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(0.3)
        return {
            "overall_risk_level": "中等",
            "risk_matrix": {
                "市场风险": {"level": "中", "probability": "高", "impact": "中"},
                "政策风险": {"level": "中", "probability": "中", "impact": "高"},
                "经营风险": {"level": "低", "probability": "中", "impact": "中"},
                "财务风险": {"level": "低", "probability": "低", "impact": "高"},
                "技术风险": {"level": "中", "probability": "中", "impact": "中"}
            },
            "mitigation_strategies": [
                "多元化产品线降低单一市场依赖",
                "加强政策跟踪与合规管理",
                "持续研发投入保持技术领先"
            ]
        }

    async def _valuation_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        await asyncio.sleep(0.3)
        return {
            "current_valuation": "PE 25x, PB 3.5x, PS 3x",
            "historical_comparison": "当前估值处于近5年40%分位",
            "peer_comparison": "较行业平均PE 22x 溢价13%",
            "dcf_fair_value": "基于DCF模型，合理估值区间80-100元",
            "valuation_conclusion": "当前估值合理偏低估，具备安全边际"
        }

    async def _generate_investment_thesis(self, data: Dict[str, Any]) -> List[str]:
        await asyncio.sleep(0.3)
        return [
            "行业处于成长期，市场空间大，公司有望持续受益",
            "公司核心竞争力突出，技术壁垒明显",
            "财务健康，现金流充裕，抗风险能力强",
            "估值处于历史低位，具备较高安全边际",
            "机构持续增持，市场认可度提升"
        ]

    async def _swot_analysis(self, data: Dict[str, Any]) -> Dict[str, List[str]]:
        await asyncio.sleep(0.3)
        return {
            "strengths": ["技术领先", "财务稳健", "品牌知名", "管理团队优秀"],
            "weaknesses": ["规模相对较小", "海外布局不足", "部分原材料依赖进口"],
            "opportunities": ["政策红利", "国产替代", "新市场拓展", "产业链整合"],
            "threats": ["竞争加剧", "原材料涨价", "国际贸易环境变化"]
        }
