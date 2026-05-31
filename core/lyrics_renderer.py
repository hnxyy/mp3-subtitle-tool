"""歌词滚动渲染器 - 同步滚动高亮"""

from PIL import Image, ImageDraw, ImageFont

from config import get_font_path, LYRICS_AREA_X, LYRICS_AREA_Y, LYRICS_AREA_W, LYRICS_AREA_H
from core.lrc_parser import LyricLine
from core.theme_engine import BaseTheme


class LyricsRenderer:
    """歌词滚动渲染器"""

    def __init__(self, theme: BaseTheme, x: int = None, y: int = None,
                 width: int = None, height: int = None):
        self.theme = theme
        self.x = x if x is not None else LYRICS_AREA_X
        self.y = y if y is not None else LYRICS_AREA_Y
        self.width = width if width is not None else LYRICS_AREA_W
        self.height = height if height is not None else LYRICS_AREA_H
        self.highlight_row = 2  # 当前行位于第2行（偏上）

    def render(self, draw: ImageDraw.Draw, highlight_idx: int, visible_lines: list):
        """渲染歌词区域（固定窗口，歌词在框内滚动，不溢出到info区域）

        Args:
            draw: PIL ImageDraw对象
            highlight_idx: 当前高亮行在visible_lines中的索引
            visible_lines: 可见的歌词行列表
        """
        font_normal = self._load_font(self.theme.fonts.lyrics_normal_size, bold=True)
        font_highlight = self._load_font(self.theme.fonts.lyrics_highlight_size, bold=True)
        line_height = self.theme.fonts.lyrics_highlight_size + self.theme.fonts.lyrics_line_spacing

        if highlight_idx < 0 or not visible_lines:
            return

        # 固定窗口：第0行始终从 self.y 开始，不随高亮行偏移
        start_y = self.y

        for i, line in enumerate(visible_lines):
            if not isinstance(line, LyricLine):
                continue

            y = start_y + i * line_height

            # 限制在显示区域内：行顶部必须在区域底部之上
            # 允许底部轻微溢出，避免最后一句被截断
            if y < self.y or y >= self.y + self.height:
                continue

            is_highlight = (i == highlight_idx)

            if is_highlight:
                font = font_highlight
                color = self.theme.colors.highlight
            else:
                font = font_normal
                color = self.theme.colors.text_secondary

            # 绘制文字（左对齐）
            draw.text((self.x, y), line.text, font=font, fill=color)

    def _load_font(self, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        path = get_font_path(bold=bold)
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            return ImageFont.load_default()
