"""磁带机主题"""

from PIL import Image, ImageDraw

from core.theme_engine import BaseTheme, ThemeColors, ThemeFonts, ThemeManager


class TapeDeckTheme(BaseTheme):
    """磁带机主题 - 复古磁带机UI，LCD显示屏风格"""

    name = "tape_deck"

    def _define_colors(self) -> ThemeColors:
        return ThemeColors(
            background=(180, 175, 165),
            background_secondary=(160, 155, 145),
            text_primary=(40, 50, 35),        # 深绿
            text_secondary=(100, 110, 90),
            highlight=(50, 180, 80),          # LCD绿色
            vinyl_base=(50, 50, 50),
            vinyl_groove=(80, 80, 80),
            vinyl_label_border=(120, 120, 120),
            spectrum_low=(60, 150, 60),
            spectrum_high=(160, 255, 100),
            pad_color=(140, 135, 125),
            accent=(200, 80, 60),
        )

    def _define_fonts(self) -> ThemeFonts:
        return ThemeFonts(
            title_size=50,
            artist_size=26,
            meta_size=18,
            lyrics_normal_size=34,
            lyrics_highlight_size=46,
            lyrics_line_spacing=18,
        )

    def draw_background(self, draw: ImageDraw.Draw, img: Image.Image) -> None:
        """米色磁带机面板 + 螺丝孔"""
        self.draw_gradient_background(
            img,
            (195, 190, 180),
            (165, 160, 150)
        )

        # 面板边框
        draw.rectangle(
            [(40, 40), (self.width - 40, self.height - 40)],
            outline=(130, 125, 115),
            width=3
        )

        # 螺丝孔装饰
        screw_color = (100, 95, 85)
        screw_positions = [(60, 60), (self.width - 60, 60), (60, self.height - 60), (self.width - 60, self.height - 60)]
        for x, y in screw_positions:
            draw.ellipse([x - 8, y - 8, x + 8, y + 8], fill=screw_color)
            draw.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(60, 55, 50))

    def draw_decorations(self, draw: ImageDraw.Draw, img: Image.Image) -> None:
        """磁带机UI元素"""
        # LED指示灯区域
        led_y = 60
        for i, color in enumerate([(255, 50, 50), (50, 255, 50), (255, 200, 50)]):
            x = self.width - 150 + i * 30
            draw.ellipse([x - 6, led_y - 6, x + 6, led_y + 6], fill=color)

        # 播放/暂停符号区域背景
        draw.rectangle(
            [(700, 80), (900, 130)],
            fill=(40, 45, 35),
            outline=(80, 85, 75),
            width=2
        )


ThemeManager.register("tape_deck", TapeDeckTheme)
