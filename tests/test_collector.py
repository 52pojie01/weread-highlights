# -*- coding: utf-8 -*-
"""
数据收集器测试

使用mock测试API调用, 验证数据收集、存储、加载等功能。
"""

import json
import os
import tempfile
import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime

from weread.collector import Collector


class TestCollector:
    """Collector 测试类"""

    def _make_collector(self, data_dir=None):
        """创建测试用收集器"""
        if data_dir is None:
            data_dir = tempfile.mkdtemp()
        return Collector(
            cookie="test_cookie",
            data_dir=data_dir,
            scorer_mode="template",
        )

    @patch("weread.collector.WeReadAPI")
    def test_init_creates_data_dir(self, mock_api_cls):
        """测试初始化创建数据目录"""
        data_dir = tempfile.mkdtemp()
        new_dir = os.path.join(data_dir, "new_subdir")
        collector = Collector(cookie="test", data_dir=new_dir)
        assert os.path.exists(new_dir)

    @patch("weread.collector.WeReadAPI")
    def test_collect_all(self, mock_api_cls):
        """测试收集所有金句"""
        # 设置mock
        mock_api = MagicMock()
        mock_api_cls.return_value = mock_api

        mock_api.get_bookshelf.return_value = [
            {"bookId": "001", "title": "测试书", "author": "作者A", "cover": ""},
        ]
        mock_api.get_bookmarks.return_value = [
            {
                "bookmarkId": "bm1",
                "text": "人生如逆旅, 我亦是行人, 曾经沧海难为水",
                "chapter": "第一章",
                "style": 0,
                "createTime": 1700000000,
            },
            {
                "bookmarkId": "bm2",
                "text": "今天",
                "chapter": "第二章",
                "style": 0,
                "createTime": 1700001000,
            },
        ]

        collector = self._make_collector()
        quotes = collector.collect_all(score_threshold=3.0)

        # 验证API调用
        mock_api.get_bookshelf.assert_called_once()
        mock_api.get_bookmarks.assert_called_once_with("001")

        # 验证结果
        assert isinstance(quotes, list)
        # 每条金句应包含书籍信息
        for q in quotes:
            assert "title" in q
            assert "author" in q
            assert "score" in q

    @patch("weread.collector.WeReadAPI")
    def test_collect_book(self, mock_api_cls):
        """测试收集单本书金句"""
        mock_api = MagicMock()
        mock_api_cls.return_value = mock_api

        mock_api.get_bookmarks.return_value = [
            {
                "bookmarkId": "bm1",
                "text": "人生如逆旅, 我亦是行人, 曾经沧海难为水",
                "chapter": "第一章",
                "style": 0,
                "createTime": 1700000000,
            },
        ]

        collector = self._make_collector()
        quotes = collector.collect_book(
            book_id="001", book_title="测试书", author="作者A"
        )

        assert isinstance(quotes, list)

    def test_save_and_load_quotes(self):
        """测试保存和加载金句数据"""
        collector = self._make_collector()

        test_quotes = [
            {"text": "第一条", "title": "书A", "score": {"总分": 8.0}},
            {"text": "第二条", "title": "书B", "score": {"总分": 6.5}},
        ]

        # 保存
        collector._save_quotes(test_quotes, filename="test_quotes.json")

        # 验证文件存在
        filepath = os.path.join(collector.data_dir, "test_quotes.json")
        assert os.path.exists(filepath)

        # 加载
        loaded = collector.load_quotes(filename="test_quotes.json")
        assert len(loaded) == 2
        assert loaded[0]["text"] == "第一条"
        assert loaded[1]["text"] == "第二条"

    def test_load_quotes_nonexistent(self):
        """测试加载不存在的文件"""
        collector = self._make_collector()
        result = collector.load_quotes(filename="nonexistent.json")
        assert result == []

    def test_save_quotes_creates_json(self):
        """测试保存的文件是有效JSON"""
        collector = self._make_collector()
        test_data = [{"text": "测试", "score": {"总分": 7.0}}]
        collector._save_quotes(test_data, filename="valid.json")

        filepath = os.path.join(collector.data_dir, "valid.json")
        with open(filepath, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        assert len(loaded) == 1

    def test_save_quotes_preserves_chinese(self):
        """测试保存时正确保留中文"""
        collector = self._make_collector()
        test_data = [{"text": "人生如逆旅, 我亦是行人"}]
        collector._save_quotes(test_data, filename="chinese.json")

        filepath = os.path.join(collector.data_dir, "chinese.json")
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        assert "人生如逆旅" in content

    def test_get_daily_quote(self):
        """测试每日推荐金句"""
        collector = self._make_collector()

        test_quotes = [
            {"text": "金句1", "title": "书1"},
            {"text": "金句2", "title": "书2"},
            {"text": "金句3", "title": "书3"},
        ]
        collector._save_quotes(test_quotes, filename="all_quotes.json")

        daily = collector.get_daily_quote()
        assert daily is not None
        assert "text" in daily
        # 同一天应该返回同一条
        daily2 = collector.get_daily_quote()
        assert daily["text"] == daily2["text"]

    def test_get_daily_quote_empty(self):
        """测试无数据时每日推荐返回None"""
        collector = self._make_collector()
        daily = collector.get_daily_quote(quotes=[])
        assert daily is None

    def test_get_daily_quote_with_input(self):
        """测试传入金句列表的每日推荐"""
        collector = self._make_collector()
        quotes = [
            {"text": "A", "title": "t"},
            {"text": "B", "title": "t"},
        ]
        result = collector.get_daily_quote(quotes=quotes)
        assert result in quotes
