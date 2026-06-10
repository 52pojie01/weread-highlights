# -*- coding: utf-8 -*-
"""
阅读卡片图片生成器

使用Pillow生成精美阅读卡片, 支持多种风格和排版方式。
"""

import os
import textwrap
from typing import Optional
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from weread.styles import CardStyle, STYLE_MINIMAL_WHITE, get_style


# 卡片默认尺寸
CARD_WIDTH = 800
CARD_HEIGHT = 1200
PADDING = 80


class CardMaker:
    """阅读卡片生成器"""

    def __init__(self, style: Optional[CardStyle] = None,
                 font_path: Optional[str] = None):
        """
        初始化卡片生成器

        Args:
            style: 卡片风格配置, 默认使用简约白
            font_path: 中文字体路径, None则使用系统默认
        """
        self.style = style or STYLE_MINIMAL_WHITE
        self.font_path = font_path or self._find_chinese_font()

    def _find_chinese_font(self) -> Optional[str]:
        """查找系统中可用的中文字体"""
        candidates = [
            # Linux - Noto Serif CJK (衬线体, 更适合文学内容)
            "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
            "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
            "/usr/share/fonts/truetype/arphic/uming.ttc",
            # Linux - Noto Sans CJK (无衬线)
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
            "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
            # macOS
            "/System/Library/Fonts/PingFang.ttc",
            "/System/Library/Fonts/STHeiti Light.ttc",
            # Windows
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simhei.ttf",
            "C:/Windows/Fonts/simsun.ttc",
        ]
        for path in candidates:
            if os.path.exists(path):
                return path
        return None

    def _load_font(self, size: int) -> ImageFont.FreeTypeFont:
        """加载指定大小的字体"""
        if self.font_path and os.path.exists(self.font_path):
            try:
                return ImageFont.truetype(self.font_path, size)
            except Exception:
                pass
        # 回退到默认字体
        return ImageFont.load_default()

    def make_card(self, quote_text: str, book_title: str,
                  author: str = "", cover_path: Optional[str] = None,
                  output_path: str = "card.png",
                  width: int = CARD_WIDTH, height: int = CARD_HEIGHT) -> str:
        """
        生成一张阅读卡片

        Args:
            quote_text: 金句文本
            book_title: 书名
            author: 作者
            cover_path: 封面图片路径(可选, 有则作为背景模糊处理)
            output_path: 输出文件路径
            width: 卡片宽度
            height: 卡片高度

        Returns:
            输出文件的路径
        """
        style = self.style

        # 创建背景
        if cover_path and os.path.exists(cover_path):
            bg = self._make_cover_bg(cover_path, width, height, style)
        else:
            bg = Image.new("RGB", (width, height), style.bg_color)

        draw = ImageDraw.Draw(bg)

        # 绘制装饰边框
        self._draw_border(draw, width, height, style)

        # 绘制金句文本(居中排版)
        quote_font = self._load_font(style.font_size_quote)
        self._draw_quote(draw, quote_text, width, height, quote_font, style)

        # 绘制装饰分隔线
        self._draw_divider(draw, width, height, style)

        # 绘制书名和作者
        title_font = self._load_font(style.font_size_title)
        meta_font = self._load_font(style.font_size_meta)
        self._draw_meta(draw, book_title, author, width, height,
                        title_font, meta_font, style)

        # 绘制水印标识
        self._draw_watermark(draw, width, height, style)

        # 保存图片
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        bg.save(output_path, "PNG", quality=95)
        return output_path

    def _make_cover_bg(self, cover_path: str, width: int, height: int,
                       style: CardStyle) -> Image.Image:
        """以封面图为基础创建模糊背景"""
        img = Image.open(cover_path).convert("RGB")
        # 拉伸到卡片尺寸
        img = img.resize((width, height), Image.LANCZOS)
        # 高斯模糊
        img = img.filter(ImageFilter.GaussianBlur(radius=30))
        # 叠加半透明遮罩, 使文字更清晰
        overlay = Image.new("RGB", (width, height), style.bg_color)
        img = Image.blend(img, overlay, style.overlay_opacity)
        return img

    def _draw_border(self, draw: ImageDraw.ImageDraw,
                     width: int, height: int, style: CardStyle):
        """绘制装饰边框"""
        bw = style.border_width
        margin = 20
        draw.rectangle(
            [margin, margin, width - margin, height - margin],
            outline=style.accent_color, width=bw
        )

    def _draw_quote(self, draw: ImageDraw.ImageDraw, text: str,
                    width: int, height: int,
                    font: ImageFont.FreeTypeFont, style: CardStyle):
        """绘制金句文本, 支持自动换行和诗意排版"""
        # 计算每行最大字符数(根据字号和卡片宽度估算)
        max_chars = self._calc_max_chars(width, style.font_size_quote)
        lines = self._wrap_text(text, max_chars)

        # 计算文本块总高度
        line_height = int(style.font_size_quote * style.line_spacing)
        total_height = len(lines) * line_height

        # 垂直居中(略偏上, 约40%位置)
        start_y = int(height * 0.35 - total_height / 2)

        # 绘制引号装饰
        quote_font = self._load_font(int(style.font_size_quote * 2.5))
        draw.text(
            (PADDING - 10, start_y - int(style.font_size_quote * 1.5)),
            "\u201C", fill=(*style.accent_color, 80), font=quote_font
        )

        # 绘制每一行
        for i, line in enumerate(lines):
            y = start_y + i * line_height
            # 文字阴影
            if style.shadow_offset > 0:
                draw.text(
                    (PADDING + style.shadow_offset, y + style.shadow_offset),
                    line, fill=(*style.bg_color, 100), font=font
                )
            # 主文字
            text_bbox = draw.textbbox((0, 0), line, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            x = (width - text_width) // 2
            draw.text((x, y), line, fill=style.text_color, font=font)

    def _draw_divider(self, draw: ImageDraw.ImageDraw,
                      width: int, height: int, style: CardStyle):
        """绘制装饰分隔线"""
        y = int(height * 0.65)
        line_width = 60
        x_center = width // 2
        draw.line(
            [(x_center - line_width, y), (x_center + line_width, y)],
            fill=style.accent_color, width=2
        )

    def _draw_meta(self, draw: ImageDraw.ImageDraw, title: str, author: str,
                   width: int, height: int,
                   title_font: ImageFont.FreeTypeFont,
                   meta_font: ImageFont.FreeTypeFont,
                   style: CardStyle):
        """绘制书名和作者信息"""
        # 书名
        y_title = int(height * 0.70)
        title_bbox = draw.textbbox((0, 0), title, font=title_font)
        title_width = title_bbox[2] - title_bbox[0]
        x_title = (width - title_width) // 2
        draw.text((x_title, y_title), title, fill=style.accent_color, font=title_font)

        # 作者
        if author:
            y_author = y_title + int(style.font_size_title * 1.8)
            author_text = f"\u2014\u2014 {author}"
            author_bbox = draw.textbbox((0, 0), author_text, font=meta_font)
            author_width = author_bbox[2] - author_bbox[0]
            x_author = (width - author_width) // 2
            draw.text((x_author, y_author), author_text,
                      fill=style.meta_color, font=meta_font)

    def _draw_watermark(self, draw: ImageDraw.ImageDraw,
                        width: int, height: int, style: CardStyle):
        """绘制底部水印标识"""
        wm_text = "\u5fae\u4fe1\u8bfb\u4e66 \u00b7 \u795e\u6765\u4e4b\u7b14"
        wm_font = self._load_font(12)
        wm_bbox = draw.textbbox((0, 0), wm_text, font=wm_font)
        wm_width = wm_bbox[2] - wm_bbox[0]
        draw.text(
            ((width - wm_width) // 2, height - 50),
            wm_text, fill=(*style.meta_color[:3],), font=wm_font
        )

    def _calc_max_chars(self, width: int, font_size: int) -> int:
        """根据卡片宽度和字号估算每行最大字符数"""
        available_width = width - PADDING * 2
        # 中文字符大约占 font_size 宽度
        return max(8, available_width // (font_size + 2))

    def _wrap_text(self, text: str, max_chars: int) -> list[str]:
        """
        智能换行, 优先在标点处断行

        Args:
            text: 原始文本
            max_chars: 每行最大字符数

        Returns:
            换行后的文本列表
        """
        text = text.strip()
        if len(text) <= max_chars:
            return [text]

        lines = []
        current = ""
        # 标点符号列表(优先在这些符号后断行)
        # 包含中英文标点
        break_chars = set("\uFF0C\u3002\uFF01\uFF1F\uFF1B\uFF1A\u3001,!?;:")

        for i, ch in enumerate(text):
            current += ch
            if len(current) >= max_chars:
                # 寻找最近的断行点
                best_break = len(current)
                for j in range(len(current) - 1, max(0, len(current) // 2 - 1), -1):
                    if current[j] in break_chars:
                        best_break = j + 1
                        break
                lines.append(current[:best_break].rstrip())
                current = current[best_break:]

        if current.strip():
            lines.append(current.strip())

        return lines

    def make_batch(self, quotes: list[dict], output_dir: str = "output/cards",
                   style_name: Optional[str] = None) -> list[str]:
        """
        批量生成卡片

        Args:
            quotes: 金句列表, 每条需包含 text, title, author 字段
            output_dir: 输出目录
            style_name: 风格名称, None则使用当前风格

        Returns:
            生成的卡片文件路径列表
        """
        if style_name:
            self.style = get_style(style_name)

        os.makedirs(output_dir, exist_ok=True)
        paths = []
        for i, q in enumerate(quotes):
            output_path = os.path.join(output_dir, f"card_{i+1:03d}.png")
            path = self.make_card(
                quote_text=q["text"],
                book_title=q.get("title", "\u672a\u77e5\u4e66\u540d"),
                author=q.get("author", ""),
                cover_path=q.get("cover_path"),
                output_path=output_path,
            )
            paths.append(path)
        return paths
