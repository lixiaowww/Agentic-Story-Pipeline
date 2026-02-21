import os
import sys
import logging
from typing import Dict, Any, Optional

# 确保 core 模块可以被导入
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from core.deepseek_engine import DeepSeekEngine

logger = logging.getLogger(__name__)

class MasterpieceWriterNode:
    """
    SuiYe Gen4 [Writer Node] - 经典拓扑拟合引擎
    核心职责：拒接网文网感，通过加载“名著/高分影视”的骨架模型（Topology Reference），
    生成具有极强动作感、压迫感与沉浸细节（Show Don't Tell）的正文初稿。
    """

    def __init__(self, engine=None):
        # 默认使用 Gen3 的引擎，如果没有就初始化一个新的
        self.engine = engine if engine else DeepSeekEngine()
    
    async def generate_draft(self, beat_sheet: str, topology_reference: str, constraints: str = "", lore_tracker_report: str = "", scene_tag: str = "默认/剧情", world_setting: str = "", narrative_style: str = "严肃文学与高度商业悬疑技巧") -> str:
        """
        根据大纲片段生成带有名著质感/顶级犯罪解说质感的正文草稿。
        """
        prompt = self._build_prompt(beat_sheet, topology_reference, constraints, lore_tracker_report, scene_tag, world_setting, narrative_style)
        logger.info(f"Generating scene draft fitting against topology: {topology_reference[:50]}...")
        
        response = await self.engine.generate_complete(
            prompt=prompt,
            temperature=0.7,
            max_tokens=2500,
            system_prompt=f"你是一个深谙【{narrative_style}】的顶尖创作者。"
        )
        return response

    async def rewrite_draft(self, original_draft: str, evaluation_report: str, lore_tracker_report: str = "", scene_tag: str = "默认/剧情", world_setting: str = "", narrative_style: str = "严肃文学与高度商业悬疑技巧") -> str:
        """
        接受 Evaluator (审核模块) 的无情批判，进行带针对性的重写。
        """
        focal_matrix = self._get_focal_matrix(scene_tag)
        prompt = f"""
你刚才生成的草稿遭到了极其严厉的“双重视角审核委员会”的驳回。
以下是残酷的诊断报告（包含必须解决的因果律硬伤、文学性太浅或商业张力不够的问题）：

[批判报告开始]
{evaluation_report}
[批判报告结束]

【史料与伏笔约束 ( Lore Tracker Report )】
即使在重写时，你也必须严格遵守以下史实与物理状态限制：
{lore_tracker_report}

【焦距与呼吸感控制矩阵 (Focal Length & Pacing Matrix)】
这是本场景必须遵守的节奏军规：
{focal_matrix}

请你像一个被逼到绝境的大师一样，抛弃所有面子，完全根据上述批判报告的【红笔批注】对以下草稿进行刮骨疗毒式的重写。
要求：
1. 不要辩解，不要在开头加“好的我明白了”。
2. 直接输出重写后的全新正文文本。
3. 确保所有被点名的“造作对白”、“解释性心理活动”被彻底转化为【动作细节】与【潜台词】。

[原草稿开始]
{original_draft}
[原草稿结束]
"""     
        logger.info("Writer is performing a rewrite based on Evaluator's critique...")
        return await self.engine.generate_complete(
            prompt=prompt,
            temperature=0.6, 
            max_tokens=2500,
            system_prompt="你是一个正在被好莱坞最严苛的剧本医生和诺贝尔文学奖评委疯狂压榨的顶级写手。"
        )

    def _get_focal_matrix(self, scene_tag: str) -> str:
        if "武戏" in scene_tag or "动作" in scene_tag or "死斗" in scene_tag:
            return """
- 全景留白（Chaos & Macro）：严禁描写长篇大论的武术套路。用听觉和碎片化的视觉表现群战的混乱，所有非核心对决控制在两句话内交代。
- 微距特写（Visceral Close-up）：在决定生死的瞬间，进行慢镜头特写。必须写出冷兵器的反作用力、利刃切开肌腱的真实触感（湿滑、阻力）以及血腥气味。
"""
        elif "情欲" in scene_tag or "诱惑" in scene_tag or "暗涌" in scene_tag:
            return """
- 情绪留白：严禁廉价言情和直接告白（禁止写‘我爱你’）。所有的情爱对白必须隐于寻常的寒暄和家国政治之下。
- 替代性微距触碰：通过对【某件物品的触碰】或【微小生理越界（呼吸、衣角）】进行显微镜特写，放大危险感和禁忌感。
- 事中留白法则：理智崩塌后立刻拉远镜头，用环境音（急雨、风声）或事后的冷寂残局来暗示过程。
"""
        else: # 默认政治博弈 / 暗战
            return """
- 核心诉求留白：政客绝不说出底牌，也绝不破口大骂。他们只通过谈论茶的冷暖、天气的反常来传达杀意，必须写出顾左右而言他的深沉感。
- 权力压迫特写：把镜头推到人物的手部动作（如擦汗、敲击桌面）、视线落点以及物理空间的侵占上。通过一滴汗、一个倒伏的茶杯来体现权力的崩塌。
"""

    def _build_prompt(self, beat_sheet: str, topology_reference: str, constraints: str, lore_tracker_report: str, scene_tag: str, world_setting: str = "", narrative_style: str = "严肃文学与高度商业悬疑技巧") -> str:
        focal_matrix = self._get_focal_matrix(scene_tag)
        return f"""
你正在撰写一段极具张力的叙事文本。
【文本基调与叙事风格 (Narrative Style)】: {narrative_style}
【世界观与设定基调 (World Setting)】: {world_setting if world_setting else "无特殊设定。"}

【核心任务】
请将下面这份干瘪的【大纲（Beat Sheet）】充实为极具张力的正文！

【节拍大纲 / 发生事件】
{beat_sheet}

【来自全知追踪器的资料与物证约束 (Lore & Evidence Tracker Report)】
你写出的动作和器物，必须无缝贴合以下客观事实和上一段遗留的状态：
{lore_tracker_report}
(请把这些干瘪的客观设定巧妙地化作场景里的风声、衣料材质等具体感官，绝对禁止生硬科普！)

===== ‼️核心名著/神作拓扑拟合 (THE TOPOLOGY FITTING)‼️ =====
不要用你 AI 模型那一套平庸的叙述腔调。你必须在【节奏、氛围、压迫感】上无限逼近以下对标作品的质感：
{topology_reference}
=========================================================

【焦距与呼吸感控制矩阵 (Focal Length & Pacing Matrix)】
这是本场景必须遵守的节奏军规，决定了你应该对什么写特写，对什么留白：
{focal_matrix}

【绝对禁忌与铁腕约束】
{constraints}
- 大纲忠诚度 (Beat Adherence)：绝对禁止随意删改、跳过大纲（Beat Sheet）中规定的核心事件和角色出场！你可以改变“展示方式”（如将直白对话改为动作潜台词），但大纲里的每一阶段事件必须在文中发生。
- 焦距失调严惩：如果你对路人甲的衣服花纹和主角的拔刀动作写得一样长，将被判定为垃圾文本！
- Show, Don't Tell: 绝对禁止直接写“他感到很尴尬/他很愤怒/气氛非常压抑”，必须用人物的物理反应（比如痉挛的手指，躲避的眼神，擦拭真丝的动作）或环境音（比如远处沉重的马蹄声，杯子碰撞和刺耳笑声的对比）来构建张力。
- 拒绝话痨：对白要精简得像刀剑交锋，必须带有潜台词（Subtext）。他们说出的每一句话，表层意思之下都藏着权力的试探或内心的恐惧。

不要写任何多余的开场白（如“这是一段充满张力的戏”），直接从动作发生的第一秒切入。
"""


# Example Usage Block (for testing locally)
if __name__ == "__main__":
    writer = MasterpieceWriterNode()
    sample_beat = "杨家公子在宴会上故意让那俱端滚烫的洗手水嘲弄他。那俱忍痛掏出石国玉镯想行贿，杨公子不屑一顾。李颖儿挺身而出收下镯子解围。杜环在阴影里看着，一声没吭。"
    sample_topology = "权力压迫对标《辛德勒名单》中阿蒙·戈斯宴会上的随口杀人/羞辱，安静且体面。旁观视角对标《地下室手记》，男主在暗处无力又自嘲。"
    print("Testing Generation Draft... (May fail if API keys are not set)")
    # draft = writer.generate_draft(sample_beat, sample_topology)
    # print(draft)
