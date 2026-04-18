"""
数据加载器 - 精简版
"""

import json
import copy
from typing import List, Optional
from pathlib import Path
from .models import Question


class Loader:
    """试题数据加载器"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.questions: List[Question] = []

    def load_json(self, path: str) -> List[Question]:
        """从JSON加载"""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        qs = []
        for item in data.get('questions', []):
            # 映射 type -> qtype
            if 'type' in item:
                item['qtype'] = item.pop('type')
            q = Question(
                id=item['id'],
                stem=item['stem'],
                answer=item['answer'],
                material=item.get('material'),
                qtype=item.get('qtype', '现代文阅读'),
                difficulty=item.get('difficulty', '中等'),
                score=item.get('score', 15),
                knowledge=item.get('knowledge', [])
            )
            qs.append(q)

        self.questions.extend(qs)
        return qs

    def load_samples(self) -> List[Question]:
        """内置示例数据"""
        samples = [
            {
                "id": "s001",
                "material": "春天是万物复苏的季节。嫩绿的小草从土里探出头来，柳树抽出新的枝条，花儿竞相开放。",
                "stem": "请分析画线句子的修辞手法及表达效果",
                "answer": "运用拟人，将小草、柳树、花儿人格化，生动形象地写出了春天生机勃勃的景象。",
                "type": "现代文阅读",
                "difficulty": "中等",
                "score": 8,
                "knowledge": ["修辞手法", "表达效果"]
            },
            {
                "id": "s002",
                "material": "老吾老以及人之老，幼吾幼以及人之幼。",
                "stem": "解释这句话的含义，并谈谈启示",
                "answer": "尊敬自己的老人，进而尊敬天下的老人；爱护自己的孩子，进而爱护天下的孩子。启示我们要推己及人，关爱他人。",
                "type": "古诗文阅读",
                "difficulty": "中等",
                "score": 10,
                "knowledge": ["文言翻译", "启示"]
            },
            {
                "id": "s003",
                "material": None,
                "stem": "以'坚持'为话题，写一篇600字作文",
                "answer": "立意明确，围绕'坚持'展开。结构完整，内容充实，语言流畅。",
                "type": "写作",
                "difficulty": "中等",
                "score": 50,
                "knowledge": ["话题作文", "立意"]
            },
            {
                "id": "s004",
                "material": "汉字构造奇妙。'休'，单人旁+木=休息。'明'，日+月=光明。",
                "stem": "分析'休'和'明'的构造特点",
                "answer": "采用会意法构造。汉字特点：以形表意，形体与意义关联，结构稳定。",
                "type": "基础知识",
                "difficulty": "简单",
                "score": 6,
                "knowledge": ["汉字构造", "会意字"]
            }
        ]

        qs = []
        for s in samples:
            # 使用深拷贝避免修改原字典
            s_copy = copy.deepcopy(s)
            s_copy['qtype'] = s_copy.pop('type', '现代文阅读')
            qs.append(Question(**s_copy))
        self.questions.extend(qs)
        return qs

    def split(self, ratio: float = 0.8) -> tuple:
        """训练/验证集分割"""
        import random
        # 复制列表避免修改原数据
        shuffled = self.questions.copy()
        random.shuffle(shuffled)
        i = int(len(shuffled) * ratio)
        return shuffled[:i], shuffled[i:]