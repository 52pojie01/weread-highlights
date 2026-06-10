# -*- coding: utf-8 -*-
"""
微信读书API模块测试

使用mock测试, 不真实调用微信读书API。
"""

import pytest
from unittest.mock import patch, MagicMock
import json

from weread.api import WeReadAPI


class TestWeReadAPI:
    """WeReadAPI 测试类"""

    def setup_method(self):
        """每个测试前初始化"""
        self.api = WeReadAPI(cookie="test_cookie_value")

    def test_init_sets_cookie(self):
        """测试初始化时正确设置cookie"""
        assert "test_cookie_value" in self.api.session.headers.get("Cookie", "")

    def test_init_sets_headers(self):
        """测试初始化时设置正确的请求头"""
        headers = self.api.session.headers
        assert "User-Agent" in headers
        assert "Mozilla" in headers["User-Agent"]

    @patch("weread.api.requests.Session.get")
    def test_get_bookshelf_returns_books(self, mock_get):
        """测试获取书架返回书籍列表"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "books": [
                {
                    "bookId": "123456",
                    "bookInfo": {
                        "bookId": "123456",
                        "title": "测试书名",
                        "author": "测试作者",
                        "cover": "https://example.com/cover.jpg",
                    }
                },
                {
                    "bookId": "789012",
                    "bookInfo": {
                        "bookId": "789012",
                        "title": "另一本书",
                        "author": "另一位作者",
                        "cover": "",
                    }
                }
            ]
        }
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        books = self.api.get_bookshelf()

        assert len(books) == 2
        assert books[0]["title"] == "测试书名"
        assert books[0]["author"] == "测试作者"
        assert books[0]["bookId"] == "123456"
        assert books[1]["title"] == "另一本书"

    @patch("weread.api.requests.Session.get")
    def test_get_bookshelf_empty(self, mock_get):
        """测试空书架"""
        mock_response = MagicMock()
        mock_response.json.return_value = {"books": []}
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        books = self.api.get_bookshelf()
        assert books == []

    @patch("weread.api.requests.Session.get")
    def test_get_bookmarks_returns_marks(self, mock_get):
        """测试获取划线笔记"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "updated": [
                {
                    "bookmarkId": "bm_001",
                    "markText": "人生如逆旅, 我亦是行人",
                    "chapter": "第一章",
                    "style": 0,
                    "createTime": 1700000000,
                },
                {
                    "bookmarkId": "bm_002",
                    "text": "这是另一条划线",
                    "chapter": "第二章",
                    "style": 1,
                    "createTime": 1700001000,
                }
            ]
        }
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        bookmarks = self.api.get_bookmarks("123456")

        assert len(bookmarks) == 2
        assert bookmarks[0]["text"] == "人生如逆旅, 我亦是行人"
        assert bookmarks[0]["chapter"] == "第一章"
        assert bookmarks[1]["text"] == "这是另一条划线"

        # 验证请求参数
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        assert call_args[1]["params"]["bookId"] == "123456" or \
               call_args[0][1]["params"]["bookId"] == "123456"

    @patch("weread.api.requests.Session.get")
    def test_get_bookmarks_empty(self, mock_get):
        """测试无划线笔记的书籍"""
        mock_response = MagicMock()
        mock_response.json.return_value = {"updated": []}
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        bookmarks = self.api.get_bookmarks("999999")
        assert bookmarks == []

    @patch("weread.api.requests.Session.get")
    def test_get_book_info(self, mock_get):
        """测试获取书籍详细信息"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "bookId": "123456",
            "title": "深入理解计算机系统",
            "author": "Randal E. Bryant",
            "isbn": "978-7-111-54493-7",
        }
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        info = self.api.get_book_info("123456")
        assert info["title"] == "深入理解计算机系统"
        assert info["author"] == "Randal E. Bryant"

    @patch("weread.api.requests.Session.get")
    def test_download_cover(self, mock_get, tmp_path):
        """测试下载封面图片"""
        # 创建一个假的图片数据
        fake_image_data = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100

        mock_response = MagicMock()
        mock_response.iter_content.return_value = [fake_image_data]
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        save_path = str(tmp_path / "cover.png")
        result = self.api.download_cover("https://example.com/cover.jpg", save_path)

        assert result == save_path
        # 验证文件被写入
        with open(save_path, "rb") as f:
            assert f.read() == fake_image_data

    def test_download_cover_empty_url(self, tmp_path):
        """测试空URL时返回空字符串"""
        result = self.api.download_cover("", str(tmp_path / "cover.png"))
        assert result == ""
