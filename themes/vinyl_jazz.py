"""黑胶爵士主题"""

from PIL import Image, ImageDraw

from core.theme_engine import BaseTheme, ThemeColors, ThemeFonts, ThemeManager


class VinylJazzTheme(BaseTheme):
    """黑胶爵士主题 - 聚光灯、金色、爵士俱乐部氛围"""

    name = "vinyl_jazz"

    def _define_colors(self) -> ThemeColors:
        return ThemeColors(
            background=(18, 18, 22),
            background_secondary=(30, 30, 35),
            text_primary=(255, 215, 140),     # 暖金色
            text_secondary=(140, 130, 120),
            highlight=(255, 190, 80),         # 亮金色
            vinyl_base=(20, 20, 22),
            vinyl_groove=(45, 45, 50),
            vinyl_label_border=(200, 170, 100),
            spectrum_low=(180, 120, 40),
            spectrum_high=(255, 210, 120),
            pad_color=(40, 38, 35),
            accent=(200, 160, 80),
        )

    def _define_fonts(self) -> ThemeFonts:
        return ThemeFonts(
            title_size=54,
            artist_size=28,
            meta_size=20,
            lyrics_normal_size=38,
            lyrics_highlight_size=50,
            lyrics_line_spacing=20,
        )

    def draw_background(self, draw: ImageDraw.Draw, img: Image.Image) -> None:
        """深灰背景 + 聚光灯效果"""
        self.draw_gradient_background(
            img,
            (35, 33, 38),
            (12, 12, 15)
        )

        # 聚光灯（中心亮，四周暗）
        cx, cy = self.width // 2, self.height // 3
        max_r = 900

        for r in range(max_r, 0, -20):
            ratio = r / max_r
            alpha = int(30 * (1 - ratio ** 2))
            color = (255, 240, 200, alpha)
            overlay = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)
            overlay_draw.ellipse(
                [cx - r, cy - r, cx + r, cy + r],
                fill=color
            )
            img.paste(overlay, (0, 0), overlay)

        self.draw_vignette(img, strength=0.6)

    def draw_decorations(self, draw: ImageDraw.Draw, img: Image.Image) -> None:
        """爵士俱乐部装饰"""
        # 底部装饰线
        draw.line(
            [(100, 950), (1820, 950)],
            fill=(80, 70, 55),
            width=1
        )


ThemeManager.register("vinyl_jazz", VinylJazzTheme)
