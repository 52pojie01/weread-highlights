"""
金句评分系统

对划线文本进行多维度评分，筛选出「金句级」标注。
支持本地模板评分和AI API评分两种模式。
"""

import re
import math
from typing import Optional


class QuoteScorer:
    """金句评分器"""

    # 评分维度
    DIMENSIONS = ["文采", "启发性", "共鸣感", "传播性"]

    # 高分关键词词典（用于模板评分）
    LITERARY_KEYWORDS = [
        "人生", "时光", "岁月", "命运", "自由", "孤独", "灵魂", "信仰",
        "永恒", "星辰", "大海", "山川", "花开", "落叶", "黄昏", "黎明",
        "温柔", "荒凉", "沉默", "微笑", "眼泪", "回忆", "远方", "故乡",
        "如同", "仿佛", "恰似", "宛如", "便是", "亦是", "终究", "不过",
    ]

    INSPIRING_KEYWORDS = [
        "智慧", "真理", "觉悟", "觉醒", "超越", "蜕变", "成长", "勇气",
        "力量", "信念", "坚持", "选择", "意义", "价值", "本质", "根源",
        "真正", "深刻", "透彻", "清醒", "独立", "思考", "反省", "领悟",
    ]

    RESONANCE_KEYWORDS = [
        "我们", "每个人", "所有人", "人间", "生活", "爱情", "亲情", "友情",
        "离别", "相聚", "失去", "拥有", "遗憾", "珍惜", "陪伴", "等待",
        "曾经", "后来", "如果", "也许", "或许", "大概", "应该", "不必",
    ]

    def __init__(self, mode: str = "template", api_key: Optional[str] = None,
                 api_endpoint: Optional[str] = None):
        """
        初始化评分器

        Args:
            mode: 评分模式 - "template"(本地模板) 或 "ai"(AI API)
            api_key: AI API密钥（ai模式时需要）
            api_endpoint: AI API端点（ai模式时需要）
        """
        self.mode = mode
        self.api_key = api_key
        self.api_endpoint = api_endpoint

    def score(self, text: str) -> dict:
        """
        对文本进行金句评分

        Args:
            text: 待评分的划线文本

        Returns:
            评分结果，包含各维度分数和总分
            {
                "文采": float,      # 0-10
                "启发性": float,    # 0-10
                "共鸣感": float,    # 0-10
                "传播性": float,    # 0-10
                "总分": float,      # 0-10
                "等级": str,        # "金句" / "佳句" / "普通"
            }
        """
        if self.mode == "ai":
            return self._score_by_ai(text)
        return self._score_by_template(text)

    def _score_by_template(self, text: str) -> dict:
        """本地模板评分：基于关键词匹配和文本特征"""
        if not text or not text.strip():
            return self._make_result(0, 0, 0, 0)

        text = text.strip()
        scores = {}

        # 文采评分：关键词匹配 + 句式美感
        literary_score = self._calc_keyword_score(text, self.LITERARY_KEYWORDS)
        literary_score += self._calc_rhetoric_score(text)
        scores["文采"] = min(10.0, literary_score)

        # 启发性评分：关键词 + 句子深度（长度适中的句子更有深度感）
        inspiring_score = self._calc_keyword_score(text, self.INSPIRING_KEYWORDS)
        inspiring_score += self._calc_depth_score(text)
        scores["启发性"] = min(10.0, inspiring_score)

        # 共鸣感评分：关键词 + 人称代词使用
        resonance_score = self._calc_keyword_score(text, self.RESONANCE_KEYWORDS)
        resonance_score += self._calc_emotion_score(text)
        scores["共鸣感"] = min(10.0, resonance_score)

        # 传播性评分：短小精悍、朗朗上口
        spread_score = self._calc_spread_score(text)
        scores["传播性"] = min(10.0, spread_score)

        # 总分：加权平均
        total = (
            scores["文采"] * 0.3 +
            scores["启发性"] * 0.3 +
            scores["共鸣感"] * 0.2 +
            scores["传播性"] * 0.2
        )

        return self._make_result(
            scores["文采"], scores["启发性"],
            scores["共鸣感"], scores["传播性"]
        )

    def _score_by_ai(self, text: str) -> dict:
        """
        AI API评分（预留接口）

        调用外部AI API对文本进行评分，返回标准化结果。
        目前作为模板，实际使用时需配置 api_key 和 api_endpoint。
        """
        # AI API调用模板（示例）
        prompt = f"""请对以下文本的「金句度」进行评分。

文本：「{text}」

请从以下四个维度分别打分（0-10分）：
1. 文采：语言是否优美、有诗意
2. 启发性：是否引人深思、有洞见
3. 共鸣感：是否能引起广泛共鸣
4. 传播性：是否适合分享传播

请以JSON格式返回：{{"文采": x, "启发性": x, "共鸣感": x, "传播性": x}}"""

        # 若未配置API，回退到模板评分
        if not self.api_key or not self.api_endpoint:
            return self._score_by_template(text)

        try:
            import requests
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
            }
            resp = requests.post(self.api_endpoint, json=payload, headers=headers, timeout=30)
            resp.raise_for_status()
            result = resp.json()
            content = result["choices"][0]["message"]["content"]

            # 解析AI返回的JSON
            import json
            scores = json.loads(content)
            return self._make_result(
                float(scores.get("文采", 5)),
                float(scores.get("启发性", 5)),
                float(scores.get("共鸣感", 5)),
                float(scores.get("传播性", 5)),
            )
        except Exception:
            # 出错时回退到模板评分
            return self._score_by_template(text)

    def _calc_keyword_score(self, text: str, keywords: list[str]) -> float:
        """基于关键词匹配计算分数"""
        count = sum(1 for kw in keywords if kw in text)
        # 用对数函数映射，避免关键词过多时分数爆炸
        if count == 0:
            return 1.0
        return 1.0 + min(5.0, math.log(count + 1) * 3.0)

    def _calc_rhetoric_score(self, text: str) -> float:
        """修辞手法检测：对仗、排比、比喻等"""
        score = 0.0
        # 检测比喻词
        metaphor_words = ["如同", "仿佛", "恰似", "宛如", "像是", "好比"]
        if any(w in text for w in metaphor_words):
            score += 1.5
        # 检测对仗（逗号分隔的两个相似长度分句）
        parts = re.split(r"[，,；;。]", text)
        parts = [p.strip() for p in parts if p.strip()]
        if len(parts) >= 2:
            lens = [len(p) for p in parts[:3]]
            if max(lens) - min(lens) <= 3 and len(set(lens)) <= 2:
                score += 2.0
        return score

    def _calc_depth_score(self, text: str) -> float:
        """深度评分：中等长度的句子通常更有深度"""
        length = len(text)
        if 15 <= length <= 80:
            return 2.5
        elif 10 <= length <= 120:
            return 1.5
        return 0.5

    def _calc_emotion_score(self, text: str) -> float:
        """情感共鸣评分"""
        score = 0.0
        # 人称代词增加代入感
        if any(w in text for w in ["我们", "你", "每个人"]):
            score += 1.5
        # 情感词汇
        emotion_words = ["爱", "恨", "思念", "孤独", "幸福", "悲伤", "快乐", "痛苦"]
        if any(w in text for w in emotion_words):
            score += 1.5
        return score

    def _calc_spread_score(self, text: str) -> float:
        """传播性评分：短小精悍更容易传播"""
        length = len(text)
        if 10 <= length <= 50:
            base = 4.0
        elif 50 < length <= 100:
            base = 2.5
        elif length < 10:
            base = 1.5
        else:
            base = 1.0
        # 有金句感的标点
        if any(text.endswith(p) for p in ["。", "！", "？", ".", "!", "?"]):
            base += 0.5
        return base

    def _make_result(self, literary: float, inspiring: float,
                     resonance: float, spread: float) -> dict:
        """生成标准化评分结果"""
        total = round(
            literary * 0.3 + inspiring * 0.3 + resonance * 0.2 + spread * 0.2, 2
        )
        if total >= 7.0:
            level = "金句"
        elif total >= 5.0:
            level = "佳句"
        else:
            level = "普通"
        return {
            "文采": round(literary, 2),
            "启发性": round(inspiring, 2),
            "共鸣感": round(resonance, 2),
            "传播性": round(spread, 2),
            "总分": total,
            "等级": level,
        }

    def batch_score(self, texts: list[str]) -> list[dict]:
        """批量评分"""
        return [self.score(t) for t in texts]

    def filter_quotes(self, bookmarks: list[dict], threshold: float = 6.0) -> list[dict]:
        """
        筛选金句级划线

        Args:
            bookmarks: 划线笔记列表，每条需包含 "text" 字段
            threshold: 总分阈值，默认6.0

        Returns:
            添加了评分信息的金句列表，按总分降序排列
        """
        results = []
        for bm in bookmarks:
            text = bm.get("text", "")
            if not text.strip():
                continue
            score_result = self.score(text)
            if score_result["总分"] >= threshold:
                enriched = {**bm, "score": score_result}
                results.append(enriched)
        results.sort(key=lambda x: x["score"]["总分"], reverse=True)
        return results
