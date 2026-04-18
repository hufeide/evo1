"""
质量评估器 - 精简版

5维度评估：完整性、准确性、清晰度、实用性、深度
"""

import re
from dataclasses import dataclass
from typing import Dict, Tuple, Optional

# 评估维度权重
DIMENSIONS = {
    "completeness": 0.20,  # 完整性
    "accuracy": 0.25,      # 准确性
    "clarity": 0.15,       # 清晰度
    "practicality": 0.20,  # 实用性
    "depth": 0.20          # 深度
}


@dataclass
class EvalResult:
    """评估结果"""
    score: float
    feedback: str
    dimensions: Dict[str, float]


class Evaluator:
    """试题分析质量评估器"""

    def __init__(self):
        self.dims = DIMENSIONS

    def evaluate(self, question, analysis: str) -> EvalResult:
        """评估分析质量，返回0-1分数和反馈"""
        d = {
            "completeness": self._eval_completeness(analysis, question.qtype),
            "accuracy": self._eval_accuracy(analysis, question.answer),
            "clarity": self._eval_clarity(analysis),
            "practicality": self._eval_practicality(analysis),
            "depth": self._eval_depth(analysis)
        }

        # 加权总分
        total = sum(d[k] * self.dims[k] for k in self.dims)

        # 生成反馈
        feedback = self._make_feedback(d)

        return EvalResult(score=total, feedback=feedback, dimensions=d)

    def _eval_completeness(self, a: str, qtype: str) -> float:
        """完整性：是否覆盖必要分析点"""
        points = {
            "现代文阅读": ["考查要点", "解题思路", "答案解析", "易错点", "答题技巧"],
            "古诗文阅读": ["考查要点", "解题思路", "内容理解", "艺术手法"],
            "写作": ["立意", "结构", "内容", "语言"],
            "基础知识": ["知识点", "解题方法", "易错提示"]
        }.get(qtype, ["考查要点", "解题思路", "答案解析"])

        found = sum(1 for p in points if p in a)
        return found / len(points) if points else 0.5

    def _eval_accuracy(self, a: str, ref: str) -> float:
        """准确性：与参考答案的契合度"""
        # 提取关键词对比
        ref_kw = set(re.findall(r'[\u4e00-\u9fa5]{2,}', ref))
        a_kw = set(re.findall(r'[\u4e00-\u9fa5]{2,}', a))
        if not ref_kw:
            return 0.5
        match = len(ref_kw & a_kw) / len(ref_kw)
        return min(1.0, 0.5 + 0.4 * match)

    def _eval_clarity(self, a: str) -> float:
        """清晰度：结构是否清晰"""
        markers = re.findall(r'^[#一二三四五六]、|^【|^第[一二三四五六]|^\\d+[.、]', a, re.MULTILINE)
        if len(markers) >= 3:
            return 0.9
        elif len(markers) >= 1:
            return 0.7
        return 0.5

    def _eval_practicality(self, a: str) -> float:
        """实用性：是否包含可操作的建议"""
        keywords = ["建议", "技巧", "方法", "注意", "应该", "要点", "步骤"]
        found = sum(1 for kw in keywords if kw in a)
        if found >= 3:
            return 0.85
        elif found >= 1:
            return 0.65
        return 0.4

    def _eval_depth(self, a: str) -> float:
        """深度：是否有深入分析"""
        depth_kw = ["本质", "规律", "原理", "原因", "为什么", "如何", "体现", "作用", "意义"]
        found = sum(1 for kw in depth_kw if kw in a)
        if found >= 4:
            return 0.9
        elif found >= 2:
            return 0.7
        return 0.5

    def _make_feedback(self, d: Dict[str, float]) -> str:
        """生成文本反馈"""
        parts = []
        if d["completeness"] < 0.6:
            parts.append("维度不完整")
        if d["accuracy"] < 0.6:
            parts.append("要点遗漏")
        if d["clarity"] < 0.6:
            parts.append("结构混乱")
        if d["practicality"] < 0.6:
            parts.append("缺乏实用建议")
        if d["depth"] < 0.6:
            parts.append("分析浅显")
        return "；".join(parts) if parts else "良好"

    def get_metric(self):
        """获取GEPA兼容的metric函数"""
        def metric(example, pred, trace=None):
            result = self.evaluate(example, pred if isinstance(pred, str) else str(pred))
            return result.score, result.feedback
        return metric