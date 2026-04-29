import asyncio
import sys
from orchestrator import ReportOrchestrator


async def run_cli_demo():
    print("\n" + "="*70)
    print("  AI智能研报生成系统 - 多Agent协作演示")
    print("="*70 + "\n")

    orchestrator = ReportOrchestrator()

    inputs = {
        "topic": "新能源汽车电池技术发展",
        "company": "宁德时代",
        "industry": "新能源动力电池",
        "report_type": "深度报告"
    }

    print("【输入参数】")
    for k, v in inputs.items():
        print(f"  {k}: {v}")
    print()

    context = await orchestrator.run_with_feedback_loop(inputs, max_iterations=2)

    print("\n" + "="*70)
    print("  执行摘要")
    print("="*70)

    summary = orchestrator.get_workflow_summary(context)
    print(f"\n工作流ID: {summary['workflow_id']}")
    print(f"执行状态: {summary['status']}")
    print(f"总耗时: {summary['duration']:.2f}秒")

    print("\n【各步骤执行详情】")
    for step in summary["steps"]:
        status_icon = "✓" if step["status"] == "completed" else "✗"
        print(f"  {status_icon} {step['name']} ({step['agent']})")
        print(f"     状态: {step['status']} | 耗时: {step['duration']:.2f}s | 重试: {step['retry_count']}")
        if step["error"]:
            print(f"     错误: {step['error']}")

    print("\n【输出产物】")
    for k, v in summary["outputs"].items():
        print(f"  • {k}: {v}")

    if "report" in context.outputs:
        report_data = context.outputs["report"].get("data", {})
        metadata = report_data.get("metadata", {})
        sections = report_data.get("sections", [])

        print("\n【研报信息】")
        print(f"  标题: {metadata.get('title', 'N/A')}")
        print(f"  行业: {metadata.get('industry', 'N/A')}")
        print(f"  日期: {metadata.get('date', 'N/A')}")
        print(f"  章节数: {len(sections)}")
        print(f"  预估字数: {report_data.get('word_count_estimate', 0)}")

        print("\n【研报章节】")
        for section in sections:
            print(f"  {section['order']}. {section['title']}")

        print("\n【研报内容预览】")
        for section in sections[:3]:
            print(f"\n--- {section['title']} ---")
            content = section['content'].strip()
            preview = content[:300] + "..." if len(content) > 300 else content
            print(preview)

    if "review_result" in context.outputs:
        review = context.outputs["review_result"].get("data", {})
        print("\n【质量审核结果】")
        print(f"  总分: {review.get('overall_score', 0):.2f}")
        print(f"  是否通过: {'是' if review.get('passed') else '否'}")

        for check_name, check_result in review.items():
            if isinstance(check_result, dict) and "score" in check_result:
                print(f"  • {check_result.get('check', check_name)}: {check_result['score']:.2f} {'✓' if check_result.get('passed') else '✗'}")

    print("\n" + "="*70)
    print("  演示结束")
    print("="*70 + "\n")

    return context


if __name__ == "__main__":
    asyncio.run(run_cli_demo())
