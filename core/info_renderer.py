"""歌曲信息渲染器"""

from PIL import Image, ImageDraw, ImageFont

from config import get_font_path, INFO_AREA_X, INFO_AREA_Y
from core.theme_engine import BaseTheme


class InfoRenderer:
    """渲染右侧上方的歌曲元数据"""

    def __init__(self, theme: BaseTheme, x: int = None, y: int = None):
        self.theme = theme
        self.x = x if x is not None else INFO_AREA_X
        self.y = y if y is not None else INFO_AREA_Y

    def render(self, draw: ImageDraw.Draw, title: str, artist: str,
               lyricist: str = "", composer: str = "") -> int:
        """渲染歌曲信息到画布

        Args:
            draw: PIL ImageDraw对象
            title: 歌名
            artist: 艺术家
            lyricist: 作词（可选）
            composer: 作曲（可选）

        Returns:
            渲染区域底部Y坐标
        """
        x = self.x
        y = self.y

        # 加载字体
        font_title = self._load_font(self.theme.fonts.title_size, bold=True)
        font_artist = self._load_font(self.theme.fonts.artist_size)
        font_meta = self._load_font(self.theme.fonts.meta_size)

        # 歌名
        draw.text((x, y), title, font=font_title, fill=self.theme.colors.text_primary)
        title_bbox = draw.textbbox((x, y), title, font=font_title)
        title_height = title_bbox[3] - title_bbox[1]

        # 艺术家
        y += title_height + 16
        draw.text((x, y), artist, font=font_artist, fill=self.theme.colors.text_secondary)
        artist_bbox = draw.textbbox((x, y), artist, font=font_artist)
        artist_height = artist_bbox[3] - artist_bbox[1]

        # 词/曲信息
        if lyricist or composer:
            y += artist_height + 12
            meta_parts = []
            if lyricist:
                meta_parts.append(f"作词: {lyricist}")
            if composer:
                meta_parts.append(f"作曲: {composer}")
            meta_text = "   ".join(meta_parts)
            draw.text((x, y), meta_text, font=font_meta, fill=self.theme.colors.text_secondary)
            meta_bbox = draw.textbbox((x, y), meta_text, font=font_meta)
            y += meta_bbox[3] - meta_bbox[1]

        return y

    def _load_font(self, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        """加载字体"""
        path = get_font_path(bold=bold)
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            return ImageFont.load_default()
