"""
GEPA 优化测试脚本 (适配 DSPy 新版本)

支持：提示词优化、经验优化、联合优化
"""

import dspy
from dspy import ChainOfThought, Predict
from dspy.teleprompt import GEPA
from gepa_v2 import Loader, Evaluator


# ========== 配置 ==========
API_BASE = "http://192.168.1.212:16000/v1"
MODEL_NAME = "Qwen3Coder"


# 配置LLM
lm = dspy.LM(f"openai/{MODEL_NAME}", api_base=API_BASE, api_key="EMPTY")
dspy.configure(lm=lm, cache=False)


# ========== 数据 ==========
loader = Loader()
trainset = loader.load_samples()

# 转换为 DSPy 格式
dspy_trainset = [
    dspy.Example(
        material=q.material or "无",
        stem=q.stem,
        answer=q.answer,
        qtype=q.qtype
    ).with_inputs("material", "stem", "answer", "qtype")
    for q in trainset
]

print(f"加载了 {len(dspy_trainset)} 道试题")


# ========== 评估器 ==========
evaluator = Evaluator()


def metric_fn(gold, pred, trace=None, pred_name=None, pred_trace=None):
    """评分函数 - DSPy GEPA 要求返回float"""
    analysis = pred.analysis if hasattr(pred, 'analysis') else str(pred)
    result = evaluator.evaluate(
        type('Q', (), {'qtype': gold.qtype, 'answer': gold.answer})(),
        analysis
    )
    return result.score  # 只返回分数


# ========== 模块 ==========
class Question(dspy.Signature):
    """试题分析任务"""
    material = dspy.InputField(desc="阅读材料")
    stem = dspy.InputField(desc="题干")
    answer = dspy.InputField(desc="参考答案")
    qtype = dspy.InputField(desc="题型")
    analysis = dspy.OutputField(desc="试题分析")


# ========== 提示词模板 ==========
PROMPT_TEMPLATE = """你是一位资深语文试题分析师。请分析以下试题：

【材料】
{material}

【题干】
{stem}

【参考答案】
{answer}

【题型】{qtype}

请从以下维度进行分析：
1. **考查要点**：核心知识点
2. **解题思路**：解题步骤
3. **答案解析**：详细解释
4. **易错点**：常见错误
5. **答题技巧**：得分要点"""


EXPERIENCE = """分析经验原则：
1. 紧扣考点：明确考查的知识点和能力
2. 逻辑清晰：分析要有条理，层次分明
3. 结合材料：答案要结合原文内容
4. 注重方法：提供可操作的解题方法
5. 关注易错：指出常见错误及避免方法"""


# ========== 优化函数 ==========
def optimize_prompt():
    """优化提示词"""
    print("\n" + "="*50)
    print("模式1: 提示词优化")
    print("="*50)

    module = ChainOfThought(Question)

    # 使用 GEPA 自动模式
    optimizer = GEPA(
        metric=metric_fn,
        auto="light",
        reflection_lm=lm,  # 添加 reflection model
        candidate_selection_strategy="pareto",
        seed=42
    )

    optimized = optimizer.compile(module, trainset=dspy_trainset[:2])
    optimized.save("optimized_prompt.json")
    print("\n✅ 提示词优化完成，已保存到 optimized_prompt.json")
    return optimized


def optimize_experience():
    """优化经验"""
    print("\n" + "="*50)
    print("模式2: 经验优化")
    print("="*50)

    class ExpAnalyze(dspy.Signature):
        material = dspy.InputField()
        stem = dspy.InputField()
        answer = dspy.InputField()
        qtype = dspy.InputField()
        experience = dspy.InputField(desc="分析经验")
        analysis = dspy.OutputField()

    exp_module = ChainOfThought(ExpAnalyze)

    optimizer = GEPA(
        metric=metric_fn,
        auto="light",
        reflection_lm=lm,
        seed=42
    )

    exp_trainset = [
        dspy.Example(
            material=e.material or "无",
            stem=e.stem,
            answer=e.answer,
            qtype=e.qtype,
            experience=EXPERIENCE
        ).with_inputs("material", "stem", "answer", "qtype", "experience")
        for e in dspy_trainset[:2]
    ]

    optimized = optimizer.compile(exp_module, trainset=exp_trainset)
    optimized.save("optimized_experience.json")
    print("\n✅ 经验优化完成，已保存到 optimized_experience.json")
    return optimized


def optimize_combined():
    """联合优化"""
    print("\n" + "="*50)
    print("模式3: 联合优化")
    print("="*50)

    class CombinedAnalyze(dspy.Signature):
        material = dspy.InputField()
        stem = dspy.InputField()
        answer = dspy.InputField()
        qtype = dspy.InputField()
        prompt = dspy.InputField(desc="分析提示词")
        experience = dspy.InputField(desc="分析经验")
        analysis = dspy.OutputField()

    combined_module = Predict(CombinedAnalyze)

    optimizer = GEPA(
        metric=metric_fn,
        auto="light",
        reflection_lm=lm,
        seed=42
    )

    combined_trainset = [
        dspy.Example(
            material=e.material or "无",
            stem=e.stem,
            answer=e.answer,
            qtype=e.qtype,
            prompt=PROMPT_TEMPLATE,
            experience=EXPERIENCE
        ).with_inputs("material", "stem", "answer", "qtype", "prompt", "experience")
        for e in dspy_trainset[:2]
    ]

    optimized = optimizer.compile(combined_module, trainset=combined_trainset)
    optimized.save("optimized_combined.json")
    print("\n✅ 联合优化完成，已保存到 optimized_combined.json")
    return optimized


def test_and_save():
    """测试并生成最终结果"""
    print("\n" + "="*50)
    print("最终测试与生成")
    print("="*50)

    module = ChainOfThought(Question)
    test_q = dspy_trainset[0]

    print(f"\n测试题目: {test_q.stem[:30]}...")

    result = module(
        material=test_q.material,
        stem=test_q.stem,
        answer=test_q.answer,
        qtype=test_q.qtype
    )

    print(f"\n生成的分析:\n{result.analysis[:500]}...")

    score, feedback = metric_fn(test_q, result)
    print(f"\n评分: {score:.3f}")
    print(f"反馈: {feedback}")

    import json
    result_data = {
        "prompt": PROMPT_TEMPLATE,
        "experience": EXPERIENCE,
        "test_result": {
            "question": test_q.stem,
            "analysis": result.analysis,
            "score": score,
            "feedback": feedback
        }
    }

    with open("final_result.json", "w", encoding="utf-8") as f:
        json.dump(result_data, f, ensure_ascii=False, indent=2)

    print("\n✅ 结果已保存到 final_result.json")
    return result_data


if __name__ == "__main__":
    print("="*50)
    print("GEPA 优化测试")
    print(f"模型: {MODEL_NAME}")
    print(f"API: {API_BASE}")
    print("="*50)

    print("\n测试API连接...")
    response = lm("你好")
    print(f"✅ 连接成功: {response[:50]}...")

    # 1. 提示词优化
    opt1 = optimize_prompt()

    # 2. 经验优化
    opt2 = optimize_experience()

    # 3. 联合优化
    opt3 = optimize_combined()

    # 4. 最终测试
    test_and_save()

    print("\n" + "="*50)
    print("🎉 全部完成！")
    print("="*50)