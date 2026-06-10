# -*- coding: utf-8 -*-
"""
卡片生成器测试

验证图片文件存在、尺寸正确、不同风格切换等功能。
"""

import os
import pytest
from PIL import Image

from weread.card_maker import CardMaker, CARD_WIDTH, CARD_HEIGHT
from weread.styles import (
    STYLE_MINIMAL_WHITE, STYLE_DARK, STYLE_WARM,
    STYLE_CLASSIC_GREEN, STYLE_TWILIGHT_BLUE, get_style, ALL_STYLES,
)


class TestCardMaker:
    """CardMaker 测试类"""

    def setup_method(self):
        """每个测试前初始化"""
        self.maker = CardMaker(style=STYLE_MINIMAL_WHITE)

    def test_make_card_creates_file(self, tmp_path):
        """测试卡片生成创建文件"""
        output = str(tmp_path / "test_card.png")
        result = self.maker.make_card(
            quote_text="人生如逆旅, 我亦是行人",
            book_title="苏轼词选",
            author="苏轼",
            output_path=output,
        )
        assert os.path.exists(result)
        assert result == output

    def test_make_card_image_size(self, tmp_path):
        """测试生成的图片尺寸正确"""
        output = str(tmp_path / "test_size.png")
        self.maker.make_card(
            quote_text="曾经沧海难为水, 除却巫山不是云",
            book_title="唐诗三百首",
            author="元稹",
            output_path=output,
        )
        img = Image.open(output)
        assert img.width == CARD_WIDTH
        assert img.height == CARD_HEIGHT

    def test_make_card_custom_size(self, tmp_path):
        """测试自定义尺寸"""
        output = str(tmp_path / "test_custom.png")
        self.maker.make_card(
            quote_text="测试文本",
            book_title="测试",
            output_path=output,
            width=400,
            height=600,
        )
        img = Image.open(output)
        assert img.width == 400
        assert img.height == 600

    def test_make_card_is_rgb(self, tmp_path):
        """测试生成的图片是RGB模式"""
        output = str(tmp_path / "test_rgb.png")
        self.maker.make_card(
            quote_text="RGB测试",
            book_title="测试",
            output_path=output,
        )
        img = Image.open(output)
        assert img.mode == "RGB"

    def test_make_card_with_long_text(self, tmp_path):
        """测试长文本换行处理"""
        long_text = (
            "在这个世界上, 有很多事情是我们无法控制的, "
            "比如天气的变化, 比如别人的看法, 比如时间的流逝, "
            "但我们可以控制自己的心态, 选择如何面对生活中的一切"
        )
        output = str(tmp_path / "test_long.png")
        result = self.maker.make_card(
            quote_text=long_text,
            book_title="人生感悟",
            output_path=output,
        )
        assert os.path.exists(result)
        img = Image.open(result)
        assert img.width == CARD_WIDTH

    def test_make_card_without_author(self, tmp_path):
        """测试无作者时的卡片生成"""
        output = str(tmp_path / "test_no_author.png")
        result = self.maker.make_card(
            quote_text="无作者测试",
            book_title="匿名作品",
            output_path=output,
        )
        assert os.path.exists(result)

    def test_make_card_with_all_styles(self, tmp_path):
        """测试所有风格都能正常生成卡片"""
        for style_name, style in ALL_STYLES.items():
            maker = CardMaker(style=style)
            output = str(tmp_path / f"test_{style_name}.png")
            result = maker.make_card(
                quote_text="风格测试: 人生如逆旅",
                book_title="风格测试",
                author="测试",
                output_path=output,
            )
            assert os.path.exists(result), f"风格 {style_name} 生成失败"
            img = Image.open(result)
            assert img.width == CARD_WIDTH
            assert img.height == CARD_HEIGHT

    def test_make_batch(self, tmp_path):
        """测试批量生成卡片"""
        output_dir = str(tmp_path / "batch")
        quotes = [
            {"text": "第一条金句", "title": "书A", "author": "作者A"},
            {"text": "第二条金句", "title": "书B", "author": "作者B"},
            {"text": "第三条金句", "title": "书C", "author": "作者C"},
        ]
        paths = self.maker.make_batch(quotes, output_dir=output_dir)

        assert len(paths) == 3
        for path in paths:
            assert os.path.exists(path)
            img = Image.open(path)
            assert img.width == CARD_WIDTH

    def test_make_batch_with_style_change(self, tmp_path):
        """测试批量生成时切换风格"""
        output_dir = str(tmp_path / "batch_style")
        quotes = [
            {"text": "测试文本", "title": "测试书", "author": "测试"},
        ]
        paths = self.maker.make_batch(
            quotes, output_dir=output_dir, style_name="dark"
        )
        assert len(paths) == 1
        # 风格应该已切换为 dark
        assert self.maker.style.name == "深色系"

    def test_wrap_text_short(self):
        """测试短文本不换行"""
        lines = self.maker._wrap_text("短文本", 100)
        assert len(lines) == 1
        assert lines[0] == "短文本"

    def test_wrap_text_long(self):
        """测试长文本正确换行"""
        text = "这是一段很长的文本, 需要被正确地换行处理, 以确保在卡片上能够美观地显示"
        lines = self.maker._wrap_text(text, 15)
        assert len(lines) > 1
        # 每行不应超过最大字符数太多(允许标点处断行的容差)
        for line in lines:
            # 允许一定的超出(因为断行点可能在标点后)
            assert len(line) <= 20 or line == lines[-1]

    def test_calc_max_chars(self):
        """测试每行最大字符数计算"""
        chars = self.maker._calc_max_chars(800, 36)
        assert chars > 0
        assert chars < 100  # 合理范围

    def test_card_file_is_valid_png(self, tmp_path):
        """测试生成的文件是有效的PNG图片"""
        output = str(tmp_path / "test_valid.png")
        self.maker.make_card(
            quote_text="PNG格式测试",
            book_title="测试",
            output_path=output,
        )
        # Pillow能打开就说明是有效图片
        img = Image.open(output)
        img.verify()  # 验证图片完整性

    def test_cover_bg_with_image(self, tmp_path):
        """测试使用封面图作为背景"""
        # 创建一个假的封面图片
        cover = Image.new("RGB", (200, 300), (100, 150, 200))
        cover_path = str(tmp_path / "cover.png")
        cover.save(cover_path)

        output = str(tmp_path / "test_cover_bg.png")
        result = self.maker.make_card(
            quote_text="封面背景测试",
            book_title="测试",
            cover_path=cover_path,
            output_path=output,
        )
        assert os.path.exists(result)
