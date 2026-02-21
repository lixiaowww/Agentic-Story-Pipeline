# Dual-Lens Agentic Story Pipeline

Welcome to the **Dual-Lens Agentic Story Pipeline**, a generic, domain-agnostic LLM text generation engine. It was originally extracted from the _Suiye MAS (Suye Chronicle)_ project and is designed to solve a fundamental problem in AI-generated text: **"The AI Voice" (AI味), bland pacing, and a lack of literary/cinematic tension.**

This pipeline forces Large Language Models (LLMs) to generate high-density, tension-filled text by utilizing a **Dual-Lens Evaluator System**—a self-correcting loop where one agent acts as a ruthless Nobel-level literary critic, and another acts as a Hollywood commercial script doctor.

---

## 🚀 Perfect Use Cases

This engine thrives on any task that requires **high information density, psychological tension, or complex narrative structures**.

- **Epic Historical Fiction** (e.g., _Suiye Chronicle_, _Game of Thrones_)
- **YouTube True Crime / Mystery Scripts** (e.g., _JCS - Criminal Psychology_, _CSB_)
- **Suspense / Thriller Screenplays**
- **Interactive Fiction / Narrative Games**

---

## 🧠 Core Architecture

The pipeline consists of three main components:

### 1. The Writer Node (`nodes/writer_node.py`)

The generator. It accepts a bare-bones `Beat Sheet` and expands it into a fully fleshed-out draft.

- **Topology Fitting**: It does not just "write a story." It is instructed to mimic the pacing, pressure, and subtext of a specific masterwork (e.g., _The Brothers Karamazov_ or _Zodiac_).
- **Focal Length Matrix**: Maps specific "Scene Tags" to rigorous camera instructions (e.g., "In an action scene, write blood and friction; leave the martial arts moves blank").

### 2. The Evaluator Node (`nodes/evaluator_node.py`)

The meat grinder. It brutally reviews the Writer's draft.

- **Deflationary Scoring**: 70/100 is considered a masterpiece. Most initial drafts score 30-50 and are rejected.
- **Causality & Logic Checking**: Will immediately reject a draft if character actions violate the defined `world_setting` or if the Writer hallucinates completely new events outside the `Beat Sheet`.
- **Red-pen Critique**: Generates a harsh JSON report directing the Writer on exactly what lines to rewrite.

### 3. The DeepSeek Engine (`core/deepseek_engine.py`)

The clean API wrapper. Defaults to `deepseek-chat` but can be configured for any compatible provider.

---

## 🛠 Quick Start: How to Use for a True Crime YouTube Channel

Here is how you can instantly repurpose this engine to write a chilling, million-view True Crime YouTube script.

### Prerequisites

1. Set your API Key: `export DEEPSEEK_API_KEY="your-api-key"`
2. Install OpenAI async library: `pip install openai`

### Example Usage Script

```python
import asyncio
from nodes.writer_node import MasterpieceWriterNode
from nodes.evaluator_node import DualLensEvaluatorNode

async def main():
    writer = MasterpieceWriterNode()
    evaluator = DualLensEvaluatorNode()

    # 1. Define the parameters for your True Crime channel
    narrative_style = "大卫·芬奇悬疑电影质感与高逼格 YouTube 犯罪解说频道风格，强调客观陈述、白描与极强的心理压迫感。"

    world_setting = "1997年韩国京畿道，东亚熟人社会的畸变，警察系统严重官僚化，暴雨与寒冬交替。所有对白必须极度克制。"

    beat_sheet = \"\"\"
    【时间节点：1997年11月4日】
    1. 警方在郊外的废弃水坑中发现一具年轻女性遗体。由于大雨，现场几乎没有任何脚印。
    2. 新来的年轻刑警试图保护现场，却被老资历的探长以“别大惊小怪”为由强行推开，并随手把烟头扔在了受害人旁边。
    3. 验尸报告显示致命伤极其干脆，凶手甚至在作案后仔细帮受害者整理了衬衫的纽扣。
    \"\"\"

    topology = "参考韩国电影《杀人回忆》。不要有任何主观的道德审判，不要说凶手有多残忍。用极致冷静的镜头特写去放大那种无处不在的窒息感。"

    # 2. Generate the first draft
    print("Generating Draft 1...")
    draft = await writer.generate_draft(
        beat_sheet=beat_sheet,
        topology_reference=topology,
        scene_tag="悬疑/案发现场勘查",
        world_setting=world_setting,
        narrative_style=narrative_style
    )

    # 3. Enter the ruthless Evaluation -> Rewrite Loop
    for attempt in range(1, 4):
        print(f"\\n--- EVALUATION ATTEMPT {attempt}/3 ---")

        report = await evaluator.evaluate_draft(
            draft_text=draft,
            current_beat=beat_sheet,
            scene_tag="悬疑/案发现场勘查",
            world_setting=world_setting
        )

        print(report.to_formatted_string())

        if report.is_acceptable(threshold=75):
            print(">>> SCRIPT APPROVED! <<<")
            break
        else:
            print(">>> Script Rejected. Rewriting... <<<")
            draft = await writer.rewrite_draft(
                original_draft=draft,
                evaluation_report=report.to_formatted_string(),
                scene_tag="悬疑/案发现场勘查",
                world_setting=world_setting,
                narrative_style=narrative_style
            )

    print("\\n### FINAL SCRIPT ###\\n")
    print(draft)

if __name__ == "__main__":
    asyncio.run(main())
```

### Why this beats generic ChatGPT for True Crime?

If you ask standard ChatGPT to write this, it will say: _"在一场可怕的暴雨中，无情的凶手犯下了不可饶恕的罪行，年轻的刑警感到了深深的绝望..."_ (Too much telling, no showing).

With the **Dual-Lens Evaluator**, the critic will punish the AI for emotional adjectives. The resulting rewrite will look like:
_"老探长吐出一口浑浊的烟圈，烟头在半空中划过一道弧线，准确地落进水坑，发出‘嘶’的一声。那本该是一枚完美的脚印。新来的刑警站在雨里，帽檐滴着水，手指死死扣住防水布的边缘。验尸单上写着：第三粒和第四粒纽扣，被重新扣过了。"_

---

## 📂 Directory Structure

```text
Agentic-Story-Pipeline/
├── core/
│   ├── __init__.py
│   └── deepseek_engine.py  # Standalone Async LLM Engine
├── nodes/
│   ├── __init__.py
│   ├── writer_node.py      # The Masterpiece Writer Agent
│   └── evaluator_node.py   # The Dual-Lens Evaluator Agent
└── README.md
```

## 🤝 Contribution & Extension

This pipeline is designed to be fully modular. You can easily plug down new `Evaluator` metrics (e.g., adding a "Historical Fact Checker" agent) or substitute the `deepseek-chat` model with local LLMs via `vLLM` or any OpenAI-compatible endpoint.
