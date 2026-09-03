"""Runnable end-to-end demo of the Dual-Lens Agentic Story Pipeline.

Runs the Writer -> Evaluator -> Rewrite loop. Without a DEEPSEEK_API_KEY the
underlying engine returns mocked output, so this script still executes the full
control flow and is safe to run in CI / dev environments.

Usage:
    python examples/demo_pipeline.py
    DEEPSEEK_API_KEY=sk-... python examples/demo_pipeline.py
"""
import asyncio
import logging
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from nodes.writer_node import MasterpieceWriterNode
from nodes.evaluator_node import DualLensEvaluatorNode

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s | %(message)s")


async def main() -> None:
    writer = MasterpieceWriterNode()
    evaluator = DualLensEvaluatorNode()

    live = bool(os.getenv("DEEPSEEK_API_KEY"))
    print(f"\n=== Dual-Lens Pipeline demo (mode: {'LIVE' if live else 'MOCK'}) ===\n")

    narrative_style = (
        "大卫·芬奇悬疑电影质感与高逼格 YouTube 犯罪解说频道风格，"
        "强调客观陈述、白描与极强的心理压迫感。"
    )
    world_setting = (
        "1997年韩国京畿道，东亚熟人社会的畸变，警察系统严重官僚化，"
        "暴雨与寒冬交替。所有对白必须极度克制。"
    )
    beat_sheet = """
    【时间节点：1997年11月4日】
    1. 警方在郊外的废弃水坑中发现一具年轻女性遗体。由于大雨，现场几乎没有任何脚印。
    2. 新来的年轻刑警试图保护现场，却被老资历的探长以"别大惊小怪"为由强行推开，并随手把烟头扔在了受害人旁边。
    3. 验尸报告显示致命伤极其干脆，凶手甚至在作案后仔细帮受害者整理了衬衫的纽扣。
    """
    topology = (
        "参考韩国电影《杀人回忆》。不要有任何主观的道德审判，不要说凶手有多残忍。"
        "用极致冷静的镜头特写去放大那种无处不在的窒息感。"
    )
    scene_tag = "悬疑/案发现场勘查"

    print("Generating Draft 1...")
    draft = await writer.generate_draft(
        beat_sheet=beat_sheet,
        topology_reference=topology,
        scene_tag=scene_tag,
        world_setting=world_setting,
        narrative_style=narrative_style,
    )
    print("\n--- DRAFT 1 ---\n" + draft + "\n")

    for attempt in range(1, 4):
        print(f"--- EVALUATION ATTEMPT {attempt}/3 ---")
        report = await evaluator.evaluate_draft(
            draft_text=draft,
            current_beat=beat_sheet,
            scene_tag=scene_tag,
            world_setting=world_setting,
        )
        print(report.to_formatted_string())

        if report.is_acceptable(threshold=75):
            print(">>> SCRIPT APPROVED! <<<")
            break

        print(">>> Script Rejected. Rewriting... <<<")
        draft = await writer.rewrite_draft(
            original_draft=draft,
            evaluation_report=report.to_formatted_string(),
            scene_tag=scene_tag,
            world_setting=world_setting,
            narrative_style=narrative_style,
        )

    print("\n### FINAL SCRIPT ###\n")
    print(draft)


if __name__ == "__main__":
    asyncio.run(main())
