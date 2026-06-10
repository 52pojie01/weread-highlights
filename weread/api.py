"""
微信读书非官方API封装

通过cookie认证，获取用户书架和划线笔记。
"""

import requests
from typing import Optional


class WeReadAPI:
    """微信读书API客户端"""

    BASE_URL = "https://i.weread.qq.com"

    # 常见请求头，模拟浏览器行为
    DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://weread.qq.com/",
    }

    def __init__(self, cookie: str):
        """
        初始化API客户端

        Args:
            cookie: 微信读书的cookie字符串
        """
        self.session = requests.Session()
        self.session.headers.update(self.DEFAULT_HEADERS)
        self.session.headers["Cookie"] = cookie

    def get_bookshelf(self) -> list[dict]:
        """
        获取用户书架上的书籍列表

        Returns:
            书籍信息列表，每本书包含 bookId, title, author 等字段
        """
        url = f"{self.BASE_URL}/shelf/friendWeReads"
        resp = self.session.get(url)
        resp.raise_for_status()
        data = resp.json()

        books = []
        # 解析书架数据，提取书籍基本信息
        shelf_data = data.get("books", data.get("shelf", []))
        if isinstance(shelf_data, list):
            for item in shelf_data:
                book_info = item.get("bookInfo", item)
                books.append({
                    "bookId": str(book_info.get("bookId", "")),
                    "title": book_info.get("title", "未知书名"),
                    "author": book_info.get("author", "未知作者"),
                    "cover": book_info.get("cover", ""),
                    "isbn": book_info.get("isbn", ""),
                })
        return books

    def get_bookmarks(self, book_id: str) -> list[dict]:
        """
        获取指定书籍的所有划线笔记

        Args:
            book_id: 书籍ID

        Returns:
            划线笔记列表，每条包含 text, chapter, style 等字段
        """
        url = f"{self.BASE_URL}/book/bookmarklist"
        params = {"bookId": book_id}
        resp = self.session.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()

        bookmarks = []
        for item in data.get("updated", []):
            bookmarks.append({
                "bookmarkId": item.get("bookmarkId", ""),
                "text": item.get("markText", item.get("text", "")),
                "chapter": item.get("chapter", ""),
                "style": item.get("style", 0),
                "createTime": item.get("createTime", 0),
            })
        return bookmarks

    def get_book_info(self, book_id: str) -> dict:
        """
        获取书籍详细信息

        Args:
            book_id: 书籍ID

        Returns:
            书籍详细信息字典
        """
        url = f"{self.BASE_URL}/book/info"
        params = {"bookId": book_id}
        resp = self.session.get(url, params=params)
        resp.raise_for_status()
        return resp.json()

    def download_cover(self, cover_url: str, save_path: str) -> str:
        """
        下载书籍封面图片

        Args:
            cover_url: 封面图片URL
            save_path: 保存路径

        Returns:
            保存的文件路径
        """
        if not cover_url:
            return ""
        resp = self.session.get(cover_url, stream=True)
        resp.raise_for_status()
        with open(save_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        return save_path
