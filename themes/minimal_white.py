"""极简白主题"""

from PIL import Image, ImageDraw

from core.theme_engine import BaseTheme, ThemeColors, ThemeFonts, ThemeManager


class MinimalWhiteTheme(BaseTheme):
    """极简白主题 - 大量留白，简洁优雅"""

    name = "minimal_white"

    def _define_colors(self) -> ThemeColors:
        return ThemeColors(
            background=(250, 250, 250),
            background_secondary=(240, 240, 240),
            text_primary=(30, 30, 30),
            text_secondary=(140, 140, 140),
            highlight=(30, 30, 30),          # 黑色加粗
            vinyl_base=(40, 40, 40),
            vinyl_groove=(70, 70, 70),
            vinyl_label_border=(200, 200, 200),
            spectrum_low=(60, 60, 60),
            spectrum_high=(180, 180, 180),
            pad_color=(230, 230, 230),
            accent=(80, 80, 80),
        )

    def _define_fonts(self) -> ThemeFonts:
        return ThemeFonts(
            title_size=52,
            artist_size=26,
            meta_size=18,
            lyrics_normal_size=36,
            lyrics_highlight_size=48,
            lyrics_line_spacing=22,
        )

    def draw_background(self, draw: ImageDraw.Draw, img: Image.Image) -> None:
        """纯白到浅灰渐变"""
        self.draw_gradient_background(
            img,
            (255, 255, 255),
            (245, 245, 245)
        )

    def draw_decorations(self, draw: ImageDraw.Draw, img: Image.Image) -> None:
        """细线分隔符"""
        # 右侧区域细线
        draw.line(
            [(720, 310), (1720, 310)],
            fill=(220, 220, 220),
            width=1
        )
        # 左侧唱片区域分隔
        draw.line(
            [(680, 100), (680, 980)],
            fill=(230, 230, 230),
            width=1
        )


ThemeManager.register("minimal_white", MinimalWhiteTheme)
