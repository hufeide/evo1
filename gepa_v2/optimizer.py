"""
DSPy GEPA 封装

用法:
    from dspy.teleprompt import GEPAPromptOptimizer  # 直接使用

    # 或使用封装
    from gepa_v2.optimizer import get_gepa
    optimizer = get_gepa(metric=my_metric, num_candidates=5)
"""

from typing import Callable


def get_gepa(
    metric: Callable,
    num_candidates: int = 5,
    max_generations: int = 10,
    max_bootstrapped_demos: int = 2,
    **kwargs
):
    """
    获取DSPy原生GEPA优化器

    Args:
        metric: 评分函数 (example, pred, trace=None) -> (score, feedback)
        num_candidates: 候选池大小
        max_generations: 最大进化代数
        max_bootstrapped_demos: 最大演示示例数

    Returns:
        GEPAPromptOptimizer 实例

    Example:
        optimizer = get_gepa(
            metric=my_metric,
            num_candidates=5,
            max_generations=10
        )
        optimized = optimizer.compile(module, trainset=trainset, valset=valset)
    """
    from dspy.teleprompt import GEPAPromptOptimizer
    return GEPAPromptOptimizer(
        metric=metric,
        num_candidates=num_candidates,
        max_bootstrapped_demos=max_bootstrapped_demos,
        max_labeled_demos=max_bootstrapped_demos,
        max_rounds=max_generations,
        **kwargs
    )