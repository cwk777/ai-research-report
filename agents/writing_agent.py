import asyncio
from typing import Dict, Any, List
from datetime import datetime
from .base import BaseAgent, AgentStatus


class WritingAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="WritingAgent",
            description="负责将分析结果转化为结构化的专业研报"
        )
        self.templates = {
            "cover": self._generate_cover,
            "executive_summary": self._generate_executive_summary,
            "industry_analysis": self._generate_industry_section,
            "company_analysis": self._generate_company_section,
            "financial_analysis": self._generate_financial_section,
            "valuation": self._generate_valuation_section,
            "risk_analysis": self._generate_risk_section,
            "investment_recommendation": self._generate_recommendation
        }

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        self.update_state(AgentStatus.RUNNING)
        research_data = input_data.get("research_data", {})
        analysis_data = input_data.get("analysis_data", {})
        report_type = input_data.get("report_type", "深度报告")

        print(f"[WritingAgent] 开始撰写研报...")

        report_sections = []
        for section_name, generator in self.templates.items():
            section = await generator(research_data, analysis_data)
            report_sections.append({
                "title": section["title"],
                "content": section["content"],
                "order": len(report_sections) + 1
            })
            print(f"[WritingAgent] 完成章节: {section['title']}")

        full_report = {
            "metadata": {
                "title": f"{research_data.get('company', '')}深度研究报告",
                "industry": research_data.get("industry", ""),
                "date": datetime.now().strftime("%Y-%m-%d"),
                "type": report_type,
                "author": "AI智能研报系统",
                "version": "1.0"
            },
            "sections": report_sections,
            "total_sections": len(report_sections),
            "word_count_estimate": sum(len(s["content"]) for s in report_sections)
        }

        self.add_to_memory("report", full_report)
        self.update_state(AgentStatus.COMPLETED, outputs=[full_report])

        print(f"[WritingAgent] 研报撰写完成，共{len(report_sections)}章节")
        return {"status": "success", "data": full_report, "agent": self.name}

    async def _generate_cover(self, research: Dict, analysis: Dict) -> Dict[str, str]:
        await asyncio.sleep(0.2)
        company = research.get("company", "目标公司")
        industry = research.get("industry", "行业")
        return {
            "title": "封面",
            "content": f"""
{'='*60}
{company} 深度研究报告
行业：{industry}
{'='*60}

报告类型：深度研究 | 评级：买入 | 目标价：95元
报告日期：{datetime.now().strftime('%Y年%m月%d日')}

【核心观点】
公司作为{industry}领域的领先企业，凭借技术优势与稳健经营，
在行业成长期有望持续扩大市场份额。当前估值合理偏低估，
首次覆盖给予"买入"评级，目标价95元，对应上行空间25%。

【关键数据】
当前股价：76元 | 市值：380亿元 | PE(TTM)：25x
2024E EPS：2.88元 | 2025E EPS：3.45元
{'='*60}
"""
        }

    async def _generate_executive_summary(self, research: Dict, analysis: Dict) -> Dict[str, str]:
        await asyncio.sleep(0.2)
        thesis = analysis.get("investment_thesis", [])
        thesis_text = "\n".join([f"  {i+1}. {t}" for i, t in enumerate(thesis)])
        company = research.get("company", "目标公司")
        industry = research.get("industry", "行业")
        return {
            "title": "投资摘要",
            "content": f"""
一、投资摘要

1.1 核心结论
    首次覆盖给予"买入"评级，目标价95元。
    我们认为{company}作为{industry}领域的龙头企业，
    具备显著的投资价值。公司在技术研发、市场拓展和运营管理
    方面均表现出色，未来三年有望保持20%以上的复合增长率。
    
1.2 投资逻辑
{thesis_text}

    基于以上逻辑，我们认为公司当前估值水平并未充分反映其
    内在价值，存在明显的估值修复空间。随着行业景气度持续
    提升和公司新产能的逐步释放，业绩有望超预期增长。

1.3 盈利预测
    预计2024-2026年营收分别为120/145/174亿元，
    同比增长20%/21%/20%；
    归母净利润分别为14.4/17.3/20.8亿元，
    同比增长25%/20%/20%。
    
    我们预计公司毛利率将维持在35%左右，净利率稳步提升至
    12%以上。随着规模效应的显现，期间费用率有望逐步下降，
    进一步释放利润空间。
    
1.4 关键假设
    - 行业需求保持15%以上的年复合增长率
    - 公司产能利用率维持在85%以上
    - 原材料价格波动幅度在±10%以内
    - 汇率波动对出口业务影响可控
    
1.5 风险提示
    原材料价格波动、市场竞争加剧、政策变化、技术迭代风险、
    宏观经济下行等可能对公司业绩产生不利影响。
"""
        }

    async def _generate_industry_section(self, research: Dict, analysis: Dict) -> Dict[str, str]:
        await asyncio.sleep(0.2)
        industry = research.get("industry_overview", {})
        industry_name = research.get("industry", "行业")
        return {
            "title": "行业分析",
            "content": f"""
二、行业分析

2.1 行业概况
    {industry_name}行业正处于快速发展阶段，{industry.get('market_size', '行业规模持续增长')}。
    从产业链角度看，上游原材料供应日趋稳定，中游制造环节技术不断突破，
    下游应用场景持续拓展，整体产业生态日益完善。
    
    从全球视角来看，中国在该领域已具备较强的国际竞争力，
    部分细分领域的技术水平已达到或接近国际领先。随着国内市场的
    持续扩容和海外市场的逐步开拓，行业龙头企业的全球市场份额
    有望进一步提升。
    
2.2 增长驱动因素
    行业增长主要受以下因素驱动：
    {chr(10).join(['    - ' + g for g in industry.get('growth_drivers', [])])}
    
    其中，政策支持为行业发展提供了良好的外部环境，
    技术升级推动产品性能持续提升和成本不断下降，
    消费升级则带来了更为广阔的市场空间。
    
2.3 行业趋势
    当前行业呈现以下发展趋势：
    {chr(10).join(['    - ' + t for t in industry.get('key_trends', [])])}
    
    这些趋势将深刻影响行业竞争格局，具备技术储备和
    转型能力的企业将在新一轮竞争中占据有利地位。
    
2.4 行业风险
    行业面临的主要风险包括：
    {chr(10).join(['    - ' + r for r in industry.get('risk_factors', [])])}
    
    企业需要通过加强供应链管理、提升产品附加值、
    拓展多元化市场等方式来应对上述风险。
    
2.5 政策环境
    政策层面，行业发展受到多项政策的影响：
    {chr(10).join(['    - ' + r for r in research.get('regulations', [])])}
    
    总体而言，政策环境对行业发展较为有利，
    但企业需要密切关注政策变化，及时调整经营策略。
"""
        }

    async def _generate_company_section(self, research: Dict, analysis: Dict) -> Dict[str, str]:
        await asyncio.sleep(0.2)
        company = research.get("company_profile", {})
        swot = analysis.get("swot", {})
        company_name = company.get('name', '目标公司')
        return {
            "title": "公司分析",
            "content": f"""
三、公司分析

3.1 公司概况
    {company_name}成立于{company.get('founded', '')}，总部位于{company.get('headquarters', '')}，
    现有员工{company.get('employees', '')}人。公司是{research.get('industry', '行业')}领域的
    领先企业，{company.get('revenue_trend', '营收持续增长')}。
    
    公司自成立以来，始终坚持技术创新驱动发展，在研发投入、
    人才建设和市场拓展方面持续发力，逐步建立起较为完善的
    产业布局和竞争优势。
    
3.2 业务结构
    公司主要业务板块包括：
    {chr(10).join(['    - ' + s for s in company.get('business_segments', [])])}
    
    各业务板块协同发展，形成了较为完整的产业生态。
    核心业务贡献主要收入和利润，创新业务则为公司未来增长
    提供新的动力。
    
3.3 竞争优势
    {company_name}的核心竞争优势体现在以下方面：
    {chr(10).join(['    - ' + s for s in swot.get('strengths', [])])}
    
    这些优势共同构成了公司的核心竞争力，使其在激烈的市场
    竞争中保持领先地位。
    
3.4 竞争劣势与改进空间
    公司目前存在的主要不足包括：
    {chr(10).join(['    - ' + w for w in swot.get('weaknesses', [])])}
    
    针对上述不足，公司正在通过加大投入、优化管理、
    引进人才等方式积极改进。
    
3.5 竞争格局
    {analysis.get('competitive_analysis', {}).get('market_position', '')}
    护城河评估：{analysis.get('competitive_analysis', {}).get('moat_assessment', '')}
    
    从竞争格局来看，行业集中度有提升趋势，龙头企业凭借
    规模、技术和品牌优势，市场份额有望进一步扩大。
"""
        }

    async def _generate_financial_section(self, research: Dict, analysis: Dict) -> Dict[str, str]:
        await asyncio.sleep(0.2)
        financial = analysis.get("financial_analysis", {})
        metrics = financial.get("key_metrics", {})
        return {
            "title": "财务分析",
            "content": f"""
四、财务分析

4.1 成长能力
    {financial.get('revenue_growth', '')}
    
    公司营收增长主要受益于行业需求旺盛和公司市场份额提升。
    从产品结构来看，高附加值产品占比持续提升，带动整体
    营收质量不断改善。从区域分布来看，国内市场仍是主要
    收入来源，但海外市场增速更快，有望成为未来重要增长点。
    
4.2 盈利能力
    {financial.get('profitability', '')}
    
    公司盈利能力处于行业中上水平，主要得益于：
    一是产品结构优化，高毛利产品占比提升；
    二是规模效应显现，单位成本持续下降；
    三是费用管控得力，期间费用率稳中有降。
    
4.3 现金流状况
    {financial.get('cash_flow', '')}
    
    健康的现金流状况反映了公司良好的经营质量和较强的
    自我造血能力。充裕的现金流为公司的研发投入、产能扩张
    和战略并购提供了有力支撑。
    
4.4 资产负债
    {financial.get('balance_sheet', '')}
    
    公司财务结构稳健，偿债能力较强。适度的杠杆水平
    既保证了股东回报，又控制了财务风险。
    
4.5 资本回报
    {financial.get('roe_roa', '')}
    
    优秀的资本回报水平表明公司具备较强的价值创造能力，
    能够为股东带来持续稳定的投资回报。
    
4.6 关键财务指标
    {chr(10).join([f'    {k}: {v}' for k, v in metrics.items()])}
    
    综合来看，公司财务状况健康，各项关键指标表现良好，
    为未来的持续发展奠定了坚实基础。
"""
        }

    async def _generate_valuation_section(self, research: Dict, analysis: Dict) -> Dict[str, str]:
        await asyncio.sleep(0.2)
        valuation = analysis.get("valuation_analysis", {})
        return {
            "title": "估值分析",
            "content": f"""
五、估值分析

5.1 当前估值水平
    {valuation.get('current_valuation', '')}
    
    从绝对估值角度看，当前估值水平反映了市场对公司
    未来增长的一定预期，但尚未完全反映其内在价值。
    
5.2 历史估值对比
    {valuation.get('historical_comparison', '')}
    
    历史估值对比显示，当前估值处于相对合理的区间，
    具备一定的安全边际。对于长期投资者而言，当前价位
    提供了较好的入场机会。
    
5.3 同业估值对比
    {valuation.get('peer_comparison', '')}
    
    与同业相比，公司估值存在一定溢价，这主要反映了
    市场对其技术领先优势和成长性的认可。考虑到公司
    更高的增长预期和更优的盈利质量，该溢价具有合理性。
    
5.4 DCF估值
    {valuation.get('dcf_fair_value', '')}
    
    DCF估值模型基于以下核心假设：
    - 预测期：10年（前5年详细预测，后5年稳定增长）
    - 永续增长率：3%
    - WACC：10%
    - 预测期营收CAGR：20%
    - 预测期净利率：12%
    
    敏感性分析显示，在WACC 9%-11%、永续增长率2%-4%的
    假设区间内，公司合理估值区间为75-115元。
    
5.5 估值结论
    {valuation.get('valuation_conclusion', '')}
    
    综合绝对估值和相对估值方法，我们认为公司当前估值
    处于合理偏低估区间，具备较好的投资性价比。
"""
        }

    async def _generate_risk_section(self, research: Dict, analysis: Dict) -> Dict[str, str]:
        await asyncio.sleep(0.2)
        risk = analysis.get("risk_assessment", {})
        matrix = risk.get("risk_matrix", {})
        return {
            "title": "风险分析",
            "content": f"""
六、风险分析

6.1 整体风险等级
    {risk.get('overall_risk_level', '中等')}
    
    基于对公司基本面、行业环境和市场因素的综合评估，
    我们认为公司整体风险水平处于中等水平，属于可控范围。
    
6.2 风险矩阵
    {chr(10).join([f'    {k}: 等级-{v.get("level", "")}, 概率-{v.get("probability", "")}, 影响-{v.get("impact", "")}' for k, v in matrix.items()])}
    
    市场风险方面，虽然行业需求总体向好，但短期波动
    可能对公司业绩产生一定影响。政策风险需要持续关注，
    特别是环保法规和产业政策的变化。经营风险和财务风险
    总体可控，公司管理水平和财务结构较为稳健。
    
6.3 风险缓释措施
    针对上述风险，公司采取了以下缓释措施：
    {chr(10).join(['    - ' + s for s in risk.get('mitigation_strategies', [])])}
    
    此外，公司还建立了完善的风险管理体系，通过
    定期风险评估、应急预案制定和持续监控改进，
    不断提升风险应对能力。
    
6.4 投资者建议
    投资者在关注公司成长性的同时，应充分认识到
    上述风险因素，根据自身的风险承受能力做出投资决策。
    建议持续关注行业政策变化、公司经营数据和竞争对手动态。
"""
        }

    async def _generate_recommendation(self, research: Dict, analysis: Dict) -> Dict[str, str]:
        await asyncio.sleep(0.2)
        company = research.get("company", "目标公司")
        return {
            "title": "投资建议",
            "content": f"""
七、投资建议

7.1 投资评级
    买入（首次覆盖）
    
    基于对公司基本面、行业前景和估值水平的综合分析，
    我们首次覆盖{company}，给予"买入"评级。
    
7.2 目标价格
    95.00元（对应2025年PE 27.5x）
    
    目标价的设定基于以下考虑：
    - 公司未来三年净利润CAGR约20%，成长性优异
    - 行业龙头应享有一定估值溢价
    - 当前市场环境下的合理风险补偿
    
7.3 上涨空间
    约25%
    
    从当前股价到目标价，预计有约25%的上涨空间。
    这一预期回报率在同类投资标的中具有吸引力。
    
7.4 投资周期
    建议持有12-18个月
    
    基于公司产能释放节奏和业绩兑现周期，
    我们预计投资主题将在未来12-18个月内逐步兑现。
    
7.5 关键催化剂
    - 2025年Q2新产能投产，产能瓶颈解除
    - 海外市场拓展取得突破，出口占比提升
    - 行业政策进一步利好，需求超预期增长
    - 新产品发布，技术领先优势扩大
    - 产业链整合推进，成本优势增强
    
7.6 情景分析
    乐观情景：目标价110元（对应2025年PE 32x）
    假设行业需求超预期，公司市场份额快速提升
    
    基准情景：目标价95元（对应2025年PE 27.5x）
    假设行业和公司发展符合预期
    
    悲观情景：目标价70元（对应2025年PE 20x）
    假设行业竞争加剧，公司增长不及预期
    
7.7 风险提示
    本报告基于公开信息分析，不构成具体投资建议。
    投资者应独立判断并承担投资风险。
    过往业绩不代表未来表现，市场有风险，投资需谨慎。

{'='*60}
免责声明：本报告由AI智能研报系统生成，仅供参考。
报告中的信息和观点基于公开资料整理，不保证其准确性和完整性。
投资者据此操作，风险自担。
{'='*60}
"""
        }
