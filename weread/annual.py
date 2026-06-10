# -*- coding: utf-8 -*-
"""
年度阅读精华合集生成器

汇总年度阅读数据, 生成精美PDF报告。
"""

import os
import json
from datetime import datetime
from typing import Optional

from PIL import Image, ImageDraw, ImageFont

from weread.card_maker import CardMaker, CARD_WIDTH, CARD_HEIGHT, PADDING
from weread.styles import CardStyle, STYLE_MINIMAL_WHITE, get_style


class AnnualReport:
    """年度阅读精华PDF报告生成器"""

    def __init__(self, data_dir: Optional[str] = None,
                 style: Optional[CardStyle] = None):
        """
        初始化年度报告生成器

        Args:
            data_dir: 金句数据目录
            style: 卡片风格
        """
        self.data_dir = data_dir or os.path.expanduser("~/.weread-highlights")
        self.style = style or STYLE_MINIMAL_WHITE
        self.card_maker = CardMaker(style=self.style)

    def load_year_quotes(self, year: Optional[int] = None) -> list[dict]:
        """
        加载指定年度的金句数据

        Args:
            year: 年份, None则使用当前年份

        Returns:
            该年度的金句列表
        """
        year = year or datetime.now().year
        all_quotes_file = os.path.join(self.data_dir, "all_quotes.json")
        if not os.path.exists(all_quotes_file):
            return []

        with open(all_quotes_file, "r", encoding="utf-8") as f:
            all_quotes = json.load(f)

        # 按创建时间筛选年度数据
        year_quotes = []
        for q in all_quotes:
            create_time = q.get("createTime", 0)
            if create_time:
                dt = datetime.fromtimestamp(create_time)
                if dt.year == year:
                    year_quotes.append(q)
            else:
                # 没有时间戳的也包含
                year_quotes.append(q)

        # 按分数排序
        year_quotes.sort(
            key=lambda x: x.get("score", {}).get("总分", 0), reverse=True
        )
        return year_quotes

    def generate_cover_page(self, year: int, quote_count: int,
                            book_count: int, output_path: str) -> str:
        """
        生成年度报告封面页

        Args:
            year: 年份
            quote_count: 金句总数
            book_count: 涉及书籍数
            output_path: 输出路径

        Returns:
            保存路径
        """
        style = self.style
        width, height = CARD_WIDTH, CARD_HEIGHT

        img = Image.new("RGB", (width, height), style.bg_color)
        draw = ImageDraw.Draw(img)

        # 绘制边框
        margin = 30
        draw.rectangle(
            [margin, margin, width - margin, height - margin],
            outline=style.accent_color, width=2
        )

        # 加载字体
        font_path = self.card_maker.font_path
        if font_path and os.path.exists(font_path):
            title_font = ImageFont.truetype(font_path, 48)
            subtitle_font = ImageFont.truetype(font_path, 28)
            stat_font = ImageFont.truetype(font_path, 22)
        else:
            title_font = ImageFont.load_default()
            subtitle_font = ImageFont.load_default()
            stat_font = ImageFont.load_default()

        # 标题: 年度阅读精华
        title = f"{year} 年度阅读精华"
        bbox = draw.textbbox((0, 0), title, font=title_font)
        tw = bbox[2] - bbox[0]
        draw.text(((width - tw) // 2, 200), title,
                  fill=style.accent_color, font=title_font)

        # 副标题
        subtitle = "神来之笔 收藏集"
        bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
        sw = bbox[2] - bbox[0]
        draw.text(((width - sw) // 2, 280), subtitle,
                  fill=style.meta_color, font=subtitle_font)

        # 统计信息
        stats = [
            f"收录金句  {quote_count} 条",
            f"涉及书籍  {book_count} 本",
            f"生成日期  {datetime.now().strftime('%Y-%m-%d')}",
        ]
        y_start = 400
        for i, stat in enumerate(stats):
            bbox = draw.textbbox((0, 0), stat, font=stat_font)
            stw = bbox[2] - bbox[0]
            draw.text(((width - stw) // 2, y_start + i * 50), stat,
                      fill=style.text_color, font=stat_font)

        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        img.save(output_path, "PNG")
        return output_path

    def generate_pdf(self, year: Optional[int] = None,
                     output_path: Optional[str] = None,
                     max_quotes: int = 50) -> str:
        """
        生成年度精华PDF

        Args:
            year: 年份, None则使用当前年份
            output_path: PDF输出路径
            max_quotes: 最多收录金句数

        Returns:
            PDF文件路径
        """
        year = year or datetime.now().year
        quotes = self.load_year_quotes(year)

        if not quotes:
            raise ValueError(f"没有找到 {year} 年的金句数据")

        # 限制数量
        quotes = quotes[:max_quotes]

        # 生成封面
        book_titles = set(q.get("title", "") for q in quotes)
        output_dir = os.path.dirname(output_path) if output_path else self.data_dir
        cover_path = os.path.join(output_dir, f"annual_{year}_cover.png")
        self.generate_cover_page(year, len(quotes), len(book_titles), cover_path)

        # 为每条金句生成卡片图片
        card_images = [Image.open(cover_path).convert("RGB")]
        for i, q in enumerate(quotes):
            card_path = os.path.join(output_dir, f"annual_{year}_{i+1:03d}.png")
            self.card_maker.make_card(
                quote_text=q.get("text", ""),
                book_title=q.get("title", ""),
                author=q.get("author", ""),
                output_path=card_path,
            )
            card_images.append(Image.open(card_path).convert("RGB"))

        # 合并为PDF
        if output_path is None:
            output_path = os.path.join(output_dir, f"annual_{year}_report.pdf")

        if card_images:
            card_images[0].save(
                output_path, "PDF", save_all=True,
                append_images=card_images[1:],
                resolution=150.0,
            )

        # 清理临时卡片文件(保留封面)
        # 不清理, 用户可能需要单张卡片

        return output_path
