"""
提示词模板 - 精简版
"""

from typing import Optional


# 基础分析模板
BASE_PROMPT = """你是一位资深语文试题分析师。请分析以下试题：

【材料】
{material}

【题干】
{stem}

【参考答案】
{answer}

【题型】{qtype} | 难度 {difficulty} | 分值 {score}分

请从以下维度进行分析：
1. **考查要点**：核心知识点
2. **解题思路**：解题步骤
3. **答案解析**：详细解释
4. **易错点**：常见错误
5. **答题技巧**：得分要点

请用专业、清晰、实用的语言进行分析。"""


# 简洁模板
QUICK_PROMPT = """请简洁分析这道语文题：

材料：{material}
题干：{stem}
答案：{answer}

输出：考查要点、解题思路、答案要点、易错点、答题技巧"""


# 详细模板
DETAIL_PROMPT = """你是一位语文教研员。请深度分析：

【材料】
{material}

【题干】{stem}
【答案】{answer}
【题型】{qtype} | 难度 {difficulty} | 分值 {score}分

请输出：
一、试题定位与价值
二、命题特点分析
三、详细解析（考查目标、解题步骤、答案构建）
四、典型错误分析
五、教学建议（重点、训练方法、拓展）"""


TEMPLATES = {
    "base": BASE_PROMPT,
    "quick": QUICK_PROMPT,
    "detail": DETAIL_PROMPT
}


def get_template(name: str = "base") -> str:
    return TEMPLATES.get(name, BASE_PROMPT)


def format_prompt(question, template: str = None) -> str:
    tpl = get_template(template)
    material = question.material or "（无）"
    knowledge = "、".join(question.knowledge) if question.knowledge else "无"
    return tpl.format(
        material=material,
        stem=question.stem,
        answer=question.answer,
        qtype=question.qtype,
        difficulty=question.difficulty,
        score=question.score,
        knowledge=knowledge
    )