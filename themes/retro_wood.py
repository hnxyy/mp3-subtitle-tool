"""复古木纹主题 - 最接近效果图的默认主题"""

from PIL import Image, ImageDraw

from core.theme_engine import BaseTheme, ThemeColors, ThemeFonts, ThemeManager


class RetroWoodTheme(BaseTheme):
    """复古木纹主题"""

    name = "retro_wood"

    def _define_colors(self) -> ThemeColors:
        return ThemeColors(
            background=(45, 32, 24),
            background_secondary=(60, 42, 30),
            text_primary=(240, 235, 230),
            text_secondary=(160, 150, 140),
            highlight=(226, 88, 62),  # 橙红色
            vinyl_base=(25, 20, 18),
            vinyl_groove=(40, 35, 32),
            vinyl_label_border=(200, 195, 190),
            spectrum_low=(180, 60, 40),
            spectrum_high=(255, 140, 100),
            pad_color=(55, 40, 28),
            accent=(200, 160, 100),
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
        """绘制深棕色渐变 + 木纹纹理 + 暗角"""
        # 基础渐变
        self.draw_gradient_background(
            img,
            (55, 38, 26),
            (35, 24, 18)
        )

        # 添加细微噪点模拟木纹质感
        pixels = img.load()
        import random
        for y in range(0, self.height, 2):
            noise = random.randint(-8, 8)
            for x in range(self.width):
                px = pixels[x, y]
                r, g, b = px[0], px[1], px[2]
                pixels[x, y] = (
                    max(0, min(255, r + noise)),
                    max(0, min(255, g + noise)),
                    max(0, min(255, b + noise)),
                )

        # 暗角
        self.draw_vignette(img, strength=0.5)

    def draw_decorations(self, draw: ImageDraw.Draw, img: Image.Image) -> None:
        """添加 subtle 装饰线"""
        # 右侧区域顶部细线
        y = 300
        draw.line(
            [(720, y), (1720, y)],
            fill=(80, 65, 50),
            width=1
        )


ThemeManager.register("retro_wood", RetroWoodTheme)
