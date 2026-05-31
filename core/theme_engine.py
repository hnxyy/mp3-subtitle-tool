"""主题引擎 - 定义和管理所有视觉主题"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable, List, Tuple

from PIL import Image, ImageDraw


@dataclass
class ThemeColors:
    """主题颜色配置"""
    background: Tuple[int, int, int]
    background_secondary: Tuple[int, int, int]
    text_primary: Tuple[int, int, int]
    text_secondary: Tuple[int, int, int]
    highlight: Tuple[int, int, int]
    vinyl_base: Tuple[int, int, int]
    vinyl_groove: Tuple[int, int, int]
    vinyl_label_border: Tuple[int, int, int]
    spectrum_low: Tuple[int, int, int]
    spectrum_high: Tuple[int, int, int]
    pad_color: Tuple[int, int, int]
    accent: Tuple[int, int, int]


@dataclass
class ThemeFonts:
    """主题字体配置"""
    title_size: int = 54
    artist_size: int = 26
    meta_size: int = 18
    lyrics_normal_size: int = 38
    lyrics_highlight_size: int = 50
    lyrics_line_spacing: int = 18


class BaseTheme(ABC):
    """主题基类"""

    name: str = "base"
    colors: ThemeColors
    fonts: ThemeFonts

    def __init__(self, width: int = 1920, height: int = 1080):
        self.width = width
        self.height = height
        self.colors = self._define_colors()
        self.fonts = self._define_fonts()

    @abstractmethod
    def _define_colors(self) -> ThemeColors:
        pass

    def _define_fonts(self) -> ThemeFonts:
        return ThemeFonts()

    @abstractmethod
    def draw_background(self, draw: ImageDraw.Draw, img: Image.Image) -> None:
        """绘制背景"""
        pass

    def draw_decorations(self, draw: ImageDraw.Draw, img: Image.Image) -> None:
        """绘制主题装饰（可选）"""
        pass

    def get_gradient_color(self, ratio: float, color1: Tuple[int, int, int], color2: Tuple[int, int, int]) -> Tuple[int, int, int]:
        """计算渐变颜色"""
        r = int(color1[0] + (color2[0] - color1[0]) * ratio)
        g = int(color1[1] + (color2[1] - color1[1]) * ratio)
        b = int(color1[2] + (color2[2] - color1[2]) * ratio)
        return (r, g, b)

    def draw_gradient_background(self, img: Image.Image, color_top: Tuple[int, int, int], color_bottom: Tuple[int, int, int]) -> None:
        """绘制垂直渐变背景"""
        pixels = img.load()
        for y in range(self.height):
            ratio = y / self.height
            color = self.get_gradient_color(ratio, color_top, color_bottom)
            for x in range(self.width):
                pixels[x, y] = color

    def draw_vignette(self, img: Image.Image, strength: float = 0.4) -> None:
        """绘制暗角效果"""
        overlay = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)

        cx, cy = self.width // 2, self.height // 2
        max_dist = ((cx ** 2 + cy ** 2) ** 0.5)

        for y in range(0, self.height, 4):
            for x in range(0, self.width, 4):
                dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                alpha = int(255 * strength * (dist / max_dist) ** 2)
                overlay_draw.rectangle([x, y, x + 3, y + 3], fill=(0, 0, 0, min(alpha, 200)))

        img.paste(overlay, (0, 0), overlay)


class ThemeManager:
    """主题管理器"""

    _themes = {}

    @classmethod
    def register(cls, name: str, theme_class: type):
        cls._themes[name] = theme_class

    @classmethod
    def get_theme(cls, name: str, width: int = 1920, height: int = 1080) -> BaseTheme:
        if name not in cls._themes:
            raise ValueError(f"未知主题: {name}，可用主题: {list(cls._themes.keys())}")
        return cls._themes[name](width, height)

    @classmethod
    def list_themes(cls) -> List[str]:
        return list(cls._themes.keys())


# 自动导入并注册所有主题
def _auto_register_themes():
    import importlib
    import os

    themes_dir = os.path.join(os.path.dirname(__file__), '..', 'themes')
    if not os.path.exists(themes_dir):
        return

    for filename in os.listdir(themes_dir):
        if filename.endswith('.py') and not filename.startswith('_'):
            module_name = f'themes.{filename[:-3]}'
            try:
                importlib.import_module(module_name)
            except Exception:
                pass


_auto_register_themes()
