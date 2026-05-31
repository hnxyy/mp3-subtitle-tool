"""赛博朋克主题"""

from PIL import Image, ImageDraw

from core.theme_engine import BaseTheme, ThemeColors, ThemeFonts, ThemeManager


class CyberpunkTheme(BaseTheme):
    """赛博朋克主题 - 霓虹、网格、未来感"""

    name = "cyberpunk"

    def _define_colors(self) -> ThemeColors:
        return ThemeColors(
            background=(10, 8, 28),
            background_secondary=(20, 15, 50),
            text_primary=(0, 255, 255),      # 青色霓虹
            text_secondary=(180, 180, 200),
            highlight=(255, 0, 128),         # 粉色霓虹
            vinyl_base=(15, 12, 35),
            vinyl_groove=(30, 25, 60),
            vinyl_label_border=(0, 255, 255),
            spectrum_low=(0, 200, 255),
            spectrum_high=(255, 0, 200),
            pad_color=(25, 20, 55),
            accent=(255, 255, 0),
        )

    def _define_fonts(self) -> ThemeFonts:
        return ThemeFonts(
            title_size=56,
            artist_size=28,
            meta_size=20,
            lyrics_normal_size=36,
            lyrics_highlight_size=50,
            lyrics_line_spacing=20,
        )

    def draw_background(self, draw: ImageDraw.Draw, img: Image.Image) -> None:
        """深蓝紫渐变 + 网格线 + 扫描线"""
        self.draw_gradient_background(
            img,
            (15, 10, 45),
            (8, 5, 20)
        )

        # 绘制网格线
        grid_color = (30, 25, 70)
        for x in range(0, self.width, 60):
            draw.line([(x, 0), (x, self.height)], fill=grid_color, width=1)
        for y in range(0, self.height, 60):
            draw.line([(0, y), (self.width, y)], fill=grid_color, width=1)

        # 扫描线效果
        for y in range(0, self.height, 3):
            overlay = Image.new('RGBA', (self.width, 1), (0, 0, 0, 30))
            img.paste(overlay, (0, y), overlay)

        self.draw_vignette(img, strength=0.4)

    def draw_decorations(self, draw: ImageDraw.Draw, img: Image.Image) -> None:
        """霓虹边框装饰"""
        # 外框霓虹
        draw.rectangle(
            [(20, 20), (self.width - 20, self.height - 20)],
            outline=(0, 255, 255),
            width=2
        )
        # 内框
        draw.rectangle(
            [(30, 30), (self.width - 30, self.height - 30)],
            outline=(255, 0, 128),
            width=1
        )


ThemeManager.register("cyberpunk", CyberpunkTheme)
