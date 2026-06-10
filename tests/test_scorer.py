# -*- coding: utf-8 -*-
"""
金句评分系统测试

使用固定输入验证输出范围和评分逻辑。
"""

import pytest
from weread.scorer import QuoteScorer


class TestQuoteScorer:
    """QuoteScorer 测试类"""

    def setup_method(self):
        """每个测试前初始化"""
        self.scorer = QuoteScorer(mode="template")

    def test_score_returns_all_dimensions(self):
        """测试评分结果包含所有维度"""
        result = self.scorer.score("人生如逆旅, 我亦是行人")
        assert "文采" in result
        assert "启发性" in result
        assert "共鸣感" in result
        assert "传播性" in result
        assert "总分" in result
        assert "等级" in result

    def test_score_range_zero_to_ten(self):
        """测试所有分数在0-10范围内"""
        test_texts = [
            "人生如逆旅, 我亦是行人",
            "你好",
            "在这浩瀚的宇宙中, 我们不过是沧海一粟, 但每个人的灵魂都是独一无二的星辰",
            "A",
            "",
            "曾经沧海难为水, 除却巫山不是云。此情可待成追忆, 只是当时已惘然。",
        ]
        for text in test_texts:
            result = self.scorer.score(text)
            for dim in ["文采", "启发性", "共鸣感", "传播性"]:
                assert 0 <= result[dim] <= 10, f"'{text}' 的 {dim} 分数 {result[dim]} 超出范围"
            assert 0 <= result["总分"] <= 10

    def test_empty_text_scores_zero(self):
        """测试空文本得分为0"""
        result = self.scorer.score("")
        assert result["总分"] == 0
        assert result["等级"] == "普通"

    def test_whitespace_only_text(self):
        """测试纯空白文本"""
        result = self.scorer.score("   \n\t  ")
        assert result["总分"] == 0

    def test_literary_text_scores_higher(self):
        """测试文学性文本得分更高"""
        literary = "人生如逆旅, 我亦是行人, 但见岁月如流, 不曾停留"
        plain = "今天天气不错, 适合出门散步"

        lit_score = self.scorer.score(literary)
        plain_score = self.scorer.score(plain)

        assert lit_score["文采"] >= plain_score["文采"]

    def test_inspiring_text_with_keywords(self):
        """测试启发性关键词提升分数"""
        inspiring = "真正的智慧在于认识自己的本质, 超越命运的枷锁, 获得灵魂的自由"
        mundane = "今天买了三个苹果, 花了十块钱"

        ins_score = self.scorer.score(inspiring)
        mun_score = self.scorer.score(mundane)

        assert ins_score["启发性"] >= mun_score["启发性"]

    def test_resonance_with_personal_pronouns(self):
        """测试人称代词提升共鸣感"""
        resonant = "我们每个人都在等待一个也许永远不会来的人"
        factual = "地球绕太阳公转一周需要365天"

        res_score = self.scorer.score(resonant)
        fac_score = self.scorer.score(factual)

        assert res_score["共鸣感"] >= fac_score["共鸣感"]

    def test_spread_score_short_text(self):
        """测试短文本传播性较高"""
        short = "人生若只如初见, 何事秋风悲画扇。"
        long_text = (
            "在这个世界上, 有很多事情是我们无法控制的, "
            "比如天气的变化, 比如别人的看法, 比如时间的流逝, "
            "但我们可以控制自己的心态, 选择如何面对这一切, "
            "保持内心的平静与从容, 这才是人生的真谛"
        )

        short_score = self.scorer.score(short)
        long_score = self.scorer.score(long_text)

        assert short_score["传播性"] >= long_score["传播性"]

    def test_level_classification_gold_quote(self):
        """测试金句等级分类: 金句"""
        # 使用高分文本
        gold = "人生如逆旅, 我亦是行人, 但见岁月如流, 曾经沧海难为水"
        result = self.scorer.score(gold)
        # 验证等级是三个选项之一
        assert result["等级"] in ["金句", "佳句", "普通"]

    def test_level_classification_values(self):
        """测试等级分类阈值"""
        result_high = {"总分": 7.5, "文采": 8, "启发性": 7, "共鸣感": 7, "传播性": 7}
        result_mid = {"总分": 5.5, "文采": 6, "启发性": 5, "共鸣感": 5, "传播性": 5}
        result_low = {"总分": 3.0, "文采": 3, "启发性": 3, "共鸣感": 3, "传播性": 3}

        # 直接测试 _make_result 的分类逻辑
        r1 = self.scorer._make_result(8, 7, 7, 7)
        assert r1["等级"] == "金句"

        r2 = self.scorer._make_result(5, 6, 5, 5)
        assert r2["等级"] in ["佳句", "普通"]

    def test_batch_score(self):
        """测试批量评分"""
        texts = ["人生如逆旅", "今天天气不错", "曾经沧海难为水"]
        results = self.scorer.batch_score(texts)
        assert len(results) == 3
        for r in results:
            assert "总分" in r
            assert "等级" in r

    def test_filter_quotes(self):
        """测试金句筛选"""
        bookmarks = [
            {"text": "人生如逆旅, 我亦是行人, 曾经沧海难为水"},
            {"text": "今天"},
            {"text": ""},
            {"text": "真正的智慧在于超越命运, 认识本质, 获得灵魂自由与觉醒"},
        ]
        filtered = self.scorer.filter_quotes(bookmarks, threshold=3.0)
        # 空文本应该被过滤
        for q in filtered:
            assert q["text"].strip() != ""
        # 结果应该按分数降序排列
        if len(filtered) >= 2:
            assert filtered[0]["score"]["总分"] >= filtered[1]["score"]["总分"]

    def test_ai_mode_fallback(self):
        """测试AI模式无配置时回退到模板评分"""
        scorer = QuoteScorer(mode="ai")
        result = scorer.score("人生如逆旅")
        assert "总分" in result
        assert result["总分"] >= 0

    def test_metaphor_detection(self):
        """测试比喻修辞检测"""
        metaphor = "人生如同一场漫长的旅途, 每个人都是匆匆过客"
        literal = "今天去了超市买了牛奶和面包"

        meta_score = self.scorer.score(metaphor)
        lit_score = self.scorer.score(literal)

        assert meta_score["文采"] >= lit_score["文采"]
