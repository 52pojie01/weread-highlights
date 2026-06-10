# -*- coding: utf-8 -*-
"""
数据收集与存储模块

收集微信读书的划线笔记, 进行评分筛选, 并持久化存储。
"""

import json
import os
from datetime import datetime
from typing import Optional

from weread.api import WeReadAPI
from weread.scorer import QuoteScorer


# 默认数据存储路径
DEFAULT_DATA_DIR = os.path.expanduser("~/.weread-highlights")


class Collector:
    """数据收集器, 负责拉取、评分、存储划线笔记"""

    def __init__(self, cookie: str, data_dir: Optional[str] = None,
                 scorer_mode: str = "template"):
        """
        初始化收集器

        Args:
            cookie: 微信读书cookie
            data_dir: 数据存储目录
            scorer_mode: 评分模式(template/ai)
        """
        self.api = WeReadAPI(cookie)
        self.scorer = QuoteScorer(mode=scorer_mode)
        self.data_dir = data_dir or DEFAULT_DATA_DIR
        os.makedirs(self.data_dir, exist_ok=True)

    def collect_all(self, score_threshold: float = 6.0) -> list[dict]:
        """
        收集所有书籍的金句级划线

        Args:
            score_threshold: 金句分数阈值

        Returns:
            筛选后的金句列表
        """
        # 获取书架
        books = self.api.get_bookshelf()
        all_quotes = []

        for book in books:
            book_id = book["bookId"]
            bookmarks = self.api.get_bookmarks(book_id)

            # 为每条划线添加书籍信息
            for bm in bookmarks:
                bm["title"] = book["title"]
                bm["author"] = book["author"]
                bm["bookId"] = book_id

            # 筛选金句
            quotes = self.scorer.filter_quotes(bookmarks, threshold=score_threshold)
            all_quotes.extend(quotes)

        # 按分数排序
        all_quotes.sort(key=lambda x: x["score"]["总分"], reverse=True)

        # 保存到本地
        self._save_quotes(all_quotes)

        return all_quotes

    def collect_book(self, book_id: str, book_title: str = "",
                     author: str = "", score_threshold: float = 5.0) -> list[dict]:
        """
        收集单本书的划线并评分

        Args:
            book_id: 书籍ID
            book_title: 书名
            author: 作者
            score_threshold: 分数阈值

        Returns:
            筛选后的金句列表
        """
        bookmarks = self.api.get_bookmarks(book_id)
        for bm in bookmarks:
            bm["title"] = book_title
            bm["author"] = author
            bm["bookId"] = book_id

        quotes = self.scorer.filter_quotes(bookmarks, threshold=score_threshold)
        self._save_quotes(quotes, filename=f"book_{book_id}.json")
        return quotes

    def _save_quotes(self, quotes: list[dict], filename: str = "all_quotes.json"):
        """保存金句数据到JSON文件"""
        filepath = os.path.join(self.data_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(quotes, f, ensure_ascii=False, indent=2)

    def load_quotes(self, filename: str = "all_quotes.json") -> list[dict]:
        """
        从本地加载金句数据

        Args:
            filename: 文件名

        Returns:
            金句列表
        """
        filepath = os.path.join(self.data_dir, filename)
        if not os.path.exists(filepath):
            return []
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_daily_quote(self, quotes: Optional[list[dict]] = None) -> Optional[dict]:
        """
        获取每日推荐金句(基于日期种子选择)

        Args:
            quotes: 金句列表, None则从本地加载

        Returns:
            今日推荐金句
        """
        if quotes is None:
            quotes = self.load_quotes()
        if not quotes:
            return None

        # 使用日期作为种子, 确保每天推荐同一条
        today = datetime.now()
        seed = today.year * 10000 + today.month * 100 + today.day
        index = seed % len(quotes)
        return quotes[index]
