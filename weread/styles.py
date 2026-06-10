"""
卡片风格配置

定义不同风格的阅读卡片视觉参数。
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CardStyle:
    """卡片风格配置"""
    name: str                           # 风格名称
    bg_color: tuple[int, int, int]      # 背景色 (RGB)
    text_color: tuple[int, int, int]    # 主文字色
    accent_color: tuple[int, int, int]  # 强调色（书名、装饰线）
    meta_color: tuple[int, int, int]    # 元信息色（作者等）
    overlay_opacity: float = 0.6        # 背景遮罩透明度
    font_size_quote: int = 36           # 金句字号
    font_size_title: int = 20           # 书名字号
    font_size_meta: int = 16            # 元信息字号
    border_width: int = 3               # 边框装饰线宽度
    corner_radius: int = 20             # 圆角半径
    shadow_offset: int = 4              # 文字阴影偏移
    line_spacing: float = 1.6           # 行间距倍数


# ===== 预设风格 =====

# 简约白：清新淡雅
STYLE_MINIMAL_WHITE = CardStyle(
    name="简约白",
    bg_color=(252, 250, 247),
    text_color=(55, 55, 55),
    accent_color=(120, 90, 60),
    meta_color=(150, 140, 130),
    overlay_opacity=0.3,
    font_size_quote=38,
    line_spacing=1.7,
)

# 深色系：沉稳内敛
STYLE_DARK = CardStyle(
    name="深色系",
    bg_color=(30, 30, 35),
    text_color=(235, 230, 220),
    accent_color=(200, 170, 120),
    meta_color=(160, 155, 145),
    overlay_opacity=0.7,
    font_size_quote=36,
    line_spacing=1.6,
)

# 暖色调：温馨治愈
STYLE_WARM = CardStyle(
    name="暖色调",
    bg_color=(255, 243, 224),
    text_color=(80, 55, 35),
    accent_color=(180, 100, 50),
    meta_color=(170, 140, 110),
    overlay_opacity=0.4,
    font_size_quote=36,
    line_spacing=1.6,
)

# 墨绿书卷：古典雅致
STYLE_CLASSIC_GREEN = CardStyle(
    name="墨绿书卷",
    bg_color=(240, 245, 238),
    text_color=(40, 60, 45),
    accent_color=(60, 100, 70),
    meta_color=(120, 145, 125),
    overlay_opacity=0.3,
    font_size_quote=36,
    line_spacing=1.6,
)

# 暮色蓝：文艺深邃
STYLE_TWILIGHT_BLUE = CardStyle(
    name="暮色蓝",
    bg_color=(235, 240, 250),
    text_color=(45, 50, 70),
    accent_color=(70, 85, 140),
    meta_color=(130, 140, 165),
    overlay_opacity=0.35,
    font_size_quote=36,
    line_spacing=1.6,
)

# 所有预设风格集合
ALL_STYLES = {
    "minimal_white": STYLE_MINIMAL_WHITE,
    "dark": STYLE_DARK,
    "warm": STYLE_WARM,
    "classic_green": STYLE_CLASSIC_GREEN,
    "twilight_blue": STYLE_TWILIGHT_BLUE,
}


def get_style(name: str) -> CardStyle:
    """
    根据名称获取卡片风格

    Args:
        name: 风格名称（英文key）

    Returns:
        对应的CardStyle配置

    Raises:
        ValueError: 风格不存在时
    """
    if name not in ALL_STYLES:
        available = ", ".join(ALL_STYLES.keys())
        raise ValueError(f"未知风格 '{name}'，可选：{available}")
    return ALL_STYLES[name]
