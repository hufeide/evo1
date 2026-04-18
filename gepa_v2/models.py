"""
核心数据模型 - 精简版
"""

from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime


@dataclass
class Question:
    """语文试题"""
    id: str
    stem: str
    answer: str
    material: Optional[str] = None
    qtype: str = "现代文阅读"
    difficulty: str = "中等"
    score: int = 15
    knowledge: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "material": self.material,
            "stem": self.stem,
            "answer": self.answer,
            "qtype": self.qtype,
            "difficulty": self.difficulty,
            "score": self.score,
            "knowledge": self.knowledge
        }


@dataclass
class Candidate:
    """进化候选（提示词）"""
    id: str
    prompt: str
    parent_id: Optional[str] = None
    scores: dict = field(default_factory=dict)

    @property
    def avg_score(self) -> float:
        return sum(self.scores.values()) / len(self.scores) if self.scores else 0.0

    def dominates(self, other: 'Candidate') -> bool:
        """帕累托支配"""
        keys = set(self.scores.keys()) | set(other.scores.keys())
        at_least_as_good = all(self.scores.get(k, 0) >= other.scores.get(k, 0) for k in keys)
        strictly_better = any(self.scores.get(k, 0) > other.scores.get(k, 0) for k in keys)
        return at_least_as_good and strictly_better

    def update_score(self, qid: str, score: float):
        self.scores[qid] = score