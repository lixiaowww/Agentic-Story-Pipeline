import os
import sys
import logging
import json
from typing import Dict, Any, List

# 确保 core 模块可以被导入
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from core.deepseek_engine import DeepSeekEngine

logger = logging.getLogger(__name__)

class EvaluatorReport:
    """内部数据结构：用于在 Writer 和 Showrunner 之间传递残酷的打分和批注。"""
    def __init__(self, raw_json: Dict[str, Any]):
        self.logic_passed = raw_json.get("logic_passed", False)
        self.logic_fatal_flaws = raw_json.get("logic_fatal_flaws", [])
        
        self.literary_score = raw_json.get("literary_score", 0)
        self.commercial_score = raw_json.get("commercial_score", 0)
        
        # 按照自适应权重计分 (Adaptive Weighting)
        # 默认 50/50，但可以在这进行倾斜
        self.literary_weight = raw_json.get("applied_literary_weight", 0.5)
        self.commercial_weight = raw_json.get("applied_commercial_weight", 0.5)
        
        self.total_score = (self.literary_score * self.literary_weight) + (self.commercial_score * self.commercial_weight)
        
        self.critique_clash = raw_json.get("critique_clash", "")
        self.actionable_advice = raw_json.get("actionable_advice", [])

    def is_acceptable(self, threshold: int = 75) -> bool:
        return self.logic_passed and self.total_score >= threshold

    def to_formatted_string(self) -> str:
        flaws = "\n".join([f"- {i}" for i in self.logic_fatal_flaws])
        advice = "\n".join([f"- {i}" for i in self.actionable_advice])
        
        return f"""
====== 💀 Dual-Lens 终极审判报告 💀 ======
【因果律排错】：{'✅ 通过' if self.logic_passed else '❌ 逻辑崩塌'}
{flaws if not self.logic_passed else ''}

【诺奖文学性（骨相）得分】：{self.literary_score} / 100 (权重: {self.literary_weight*100}%)
【商业张力（皮相）得分】：{self.commercial_score} / 100 (权重: {self.commercial_weight*100}%)
【综合评分】：{self.total_score:.1f}

【双视角博弈冲突】：
{self.critique_clash}

【红笔勒令修改指南 (Actionable Advice)】：
{advice}
===========================================
"""

class DualLensEvaluatorNode:
    """
    SuiYe Gen4 [Evaluator Node] - 绞肉机式的文本审核中枢
    执行严苛的通货紧缩打分机制，排查因果律硬伤。
    """
    def __init__(self, engine=None):
        self.engine = engine if engine else DeepSeekEngine()

    async def evaluate_draft(self, draft_text: str, current_beat: str, scene_tag: str = "默认/剧情", world_setting: str = "") -> EvaluatorReport:
        """
        对 Writer 生成的生肉草稿进行无情的双视角剖析。
        基于 scene_tag (如 '追逃动作', '庙堂辩论') 自适应配置打分权重比例，防止极端体裁在 50/50 权重下崩盘。
        """
        logger.info(f"Evaluator is scrutinizing the draft with Adaptive Weighting for [{scene_tag}]...")
        
        prompt = self._build_evaluation_prompt(draft_text, current_beat, scene_tag, world_setting)
        
        response = await self.engine.generate_complete(
            prompt=prompt,
            temperature=0.2,
            max_tokens=2000,
            system_prompt="你是一个极其刻薄、追求完美的文学主编，也是一个被好莱坞票房规训出的剧本鉴定师。严禁任何逢迎。"
        )
        
        # 解析 JSON 
        parsed_data = self._parse_json_from_response(response)
        if not parsed_data:
            logger.error("Failed to parse JSON from Evaluator response. Faking a failed report to trigger rewrite.")
            parsed_data = {
                "logic_passed": False,
                "logic_fatal_flaws": ["模型未能按结构输出深度评审，直接打回重写。"],
                "literary_score": 30,
                "commercial_score": 30,
                "applied_literary_weight": 0.5,
                "applied_commercial_weight": 0.5,
                "critique_clash": "评估模块解析崩溃，说明原文本可读性或结构过于混乱。",
                "actionable_advice": ["重新梳理段落逻辑，确保语言清晰不啰嗦。"]
            }
        
        return EvaluatorReport(parsed_data)

    def _get_focal_matrix_rules(self, scene_tag: str) -> str:
        if "武戏" in scene_tag or "动作" in scene_tag or "死斗" in scene_tag:
            return "审核【战斗焦距】：群战是否足够留白？生死瞬间是否给足了冰冷、血腥的微距特写？有无流于俗套的武术套路兵器描写？"
        elif "情欲" in scene_tag or "诱惑" in scene_tag or "暗涌" in scene_tag:
            return "审核【情爱焦距】：是否有哪怕一句直白廉价的表白？张力是否建立在微小物品的触界和物理拉扯上？高潮过后是否立刻冷酷留白？"
        else: # 默认政治博弈 / 暗战
            return "审核【政治焦距】：政客是否犯了把底牌和威胁大声说出来的低级错误？有没有通过眼神、空间占有、把玩物件来构建权力阶梯？"

    def _build_evaluation_prompt(self, draft_text: str, beat_sheet: str, scene_tag: str, world_setting: str = "") -> str:
        
        # Dynamic Weighting Instruction Builder
        weight_instruction = ""
        if "武戏" in scene_tag or "动作" in scene_tag or "逃亡" in scene_tag:
            weight_instruction = "当前为【偏商业张力】的高压情境，请应用 畅销书权重(0.85) / 诺奖权重(0.15)。如果节奏够快、冲突爆表，即使内心读白偏少也应给予高综合评分。"
        else:
            weight_instruction = "当前为【偏文戏暗战】的深度思辨情境，请应用 诺奖权重(0.85) / 畅销书权重(0.15)。重点打击为了商业迎合而加入的生硬反转和爆米花爽文套路，要求无形的阶级压迫感和宿命感。"

        focal_rules = self._get_focal_matrix_rules(scene_tag)

        return f"""
请你对这篇草稿进行极度严苛的【双重视角】评估。
草稿原本对应的剧情大纲是：{beat_sheet}
本场景的属性标签 (Scene Tag) 为：{scene_tag}

【世界观与设定基调 (World Setting)】:
{world_setting if world_setting else "无特殊设定。"}

【动态权重指令】：{weight_instruction}
【焦距与呼吸感审查】：{focal_rules}

【审稿草稿原文】：
{draft_text}

【审判原则（CRITICAL REDLINES）】
1. **冰冷的对抗性**：不准拍马屁，不准说“尽管如此，这段描写依然精彩”。差就是差，直接痛骂。
2. **通货紧缩打分**：70分是极其优秀的大师之作。这篇草稿大概率只有 40-50 分。给我压分！
3. **因果律找茬**：如果角色做出的动作不符合【世界观与设定基调】中的阶级规矩或世界逻辑，或者仅仅为了推动剧情而降智，立刻判定逻辑崩塌 (`logic_passed`: false)。
4. **焦距失调**：如果作者在无关紧要的背景元素上浪费笔墨，或者在需要极度特写的生死/情欲/权力交锋处轻描淡写，必须在严厉扣除[诺奖文学分]，并在 `actionable_advice` 中勒令重构信息密度。
5. **大纲忠诚度（新红线）**：草稿必须严格包含原大纲（Beat Sheet）中的所有核心事件阶段。如果作者擅自删除了大纲中某个人物的出场、某段特定的互动（例如该有的辩论没了），立刻判定逻辑崩塌 (`logic_passed`: false)，并在 `logic_fatal_flaws` 中无情指出漏写的情节。

请必须、务必以纯 JSON 格式输出你的评估结果，不要包含任何前排废话。格式如下：
{{
    "logic_passed": true/false (因果律、行为逻辑、以及【大纲忠诚度】是否合格),
    "logic_fatal_flaws": ["列举1-3条强行降智、反社会常理、严重违反【焦距审查】或【漏写大纲核心事件】的硬伤，如果没有填空数组"],
    "literary_score": 0-100的整数 (评委A诺奖视角打分，重点考核潜台词和焦距控制),
    "commercial_score": 0-100的整数 (评委B畅销书视角打分，重点考核冲突节奏和感官刺激),
    "applied_literary_weight": 写入根据情境分配的诺奖视角权重 (如 0.85 或 0.15),
    "applied_commercial_weight": 写入根据情境分配的商业视角权重 (如 0.85 或 0.15),
    "critique_clash": "诺奖评委和畅销书评委对该文本进行激烈的对骂与争论。",
    "actionable_advice": [
        "针对性建议1：例如 [重构-大纲忠诚度] 你漏写了第一阶段的吟诗与抱负，必须加回去！",
        "针对性建议2：例如 [深化-特写] 把杜环退半步时踩响落叶的声音，以及他靴底的潮湿感放大描写。"
    ]
}}
"""

    def _parse_json_from_response(self, text: str) -> Dict[str, Any]:
        """尝试从大模型输出中极其粗暴地提取有效的 JSON 数据"""
        try:
            # 去除可能的 markdown 标记
            text = text.strip()
            if text.startswith('```json'):
                text = text[7:]
            if text.startswith('```'):
                text = text[3:]
            if text.endswith('```'):
                text = text[:-3]
            text = text.strip()
            return json.loads(text)
        except json.JSONDecodeError as e:
            logger.error(f"JSON Parsing Error in Evaluator: {e}\nRaw Text: {text}")
            return {}

if __name__ == "__main__":
    eval_node = DualLensEvaluatorNode()
    sample_draft = "杨公子看着那俱送来的玉镯，说：‘这玉镯真好看，谢谢你啊王子’。然后那俱说：‘哪里哪里，应该的’。李颖儿觉得他们很无聊。"
    beat = "杨公子当众羞辱那俱，李颖儿解围。"
    print("Testing Evaluator... (Expecting it to be severely shredded)")
    # report = eval_node.evaluate_draft(sample_draft, beat)
    # print(report.to_formatted_string())
