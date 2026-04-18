"""
GEPA - 遗传进化提示词优化器

核心组件 + DSPy GEPA封装
"""

from .models import Question, Candidate
from .loader import Loader
from .evaluator import Evaluator, EvalResult
from .templates import get_template, format_prompt, TEMPLATES
from .optimizer import get_gepa

__version__ = "0.3.0"

__all__ = [
    # 模型
    "Question",
    "Candidate",

    # 加载器
    "Loader",

    # 评估器
    "Evaluator",
    "EvalResult",

    # 模板
    "get_template",
    "format_prompt",
    "TEMPLATES",

    # 优化器
    "get_gepa",  # DSPy原生GEPA
]


# 快速工具
def load_samples() -> list:
    """加载示例试题"""
    return Loader().load_samples()


def create_evaluator() -> Evaluator:
    """创建评估器"""
    return Evaluator()


# ========== DSPy GEPA 使用 ==========

EXAMPLE = '''
# 完整使用示例

import dspy
from dspy.teleprompt import GEPAPromptOptimizer
from gepa_v2 import Loader, Evaluator

# 1. 配置模型
lm = dspy.LM('openai/gpt-4o-mini')
dspy.configure(lm=lm)

# 2. 加载数据
loader = Loader()
trainset = loader.load_samples()

# 3. 定义模块
class Analyze(dspy.Signature):
    """分析试题"""
    question = dspy.InputField()
    analysis = dspy.OutputField()

module = dspy.ChainOfThought(Analyze)

# 4. 定义metric
evaluator = Evaluator()
def metric(example, pred, trace=None):
    result = evaluator.evaluate(example, pred.analysis if hasattr(pred, 'analysis') else str(pred))
    return result.score, result.feedback

# 5. 使用GEPA优化
optimizer = GEPAPromptOptimizer(
    metric=metric,
    num_candidates=5,
    max_bootstrapped_demos=2
)
optimized = optimizer.compile(module, trainset=trainset)
optimized.save("optimized.json")
'''