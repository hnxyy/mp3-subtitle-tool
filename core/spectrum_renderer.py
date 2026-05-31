"""频谱VU表渲染器 - 细密柱状频谱"""

from PIL import Image, ImageDraw

import numpy as np

from config import SPECTRUM_AREA_Y
from core.theme_engine import BaseTheme


class SpectrumRenderer:
    """频谱VU表渲染器"""

    def __init__(self, theme: BaseTheme, n_bars: int = 72,
                 y: int = None, center_x: int = None):
        self.theme = theme
        self.n_bars = n_bars
        self.bar_width = 8
        self.bar_gap = 3
        self.bar_max_height = 100
        self.y = y if y is not None else SPECTRUM_AREA_Y
        self.center_x = center_x if center_x is not None else (theme.width // 2)

        # 计算总宽度并居中
        total_width = n_bars * (self.bar_width + self.bar_gap) - self.bar_gap
        self.start_x = self.center_x - total_width // 2

    def render(self, draw: ImageDraw.Draw, spectrum_data: np.ndarray):
        """渲染频谱柱状图

        Args:
            draw: PIL ImageDraw对象
            spectrum_data: shape为(n_bars,)的numpy数组，值域[0,1]
        """
        if len(spectrum_data) != self.n_bars:
            # 重采样到正确数量（使用numpy线性插值）
            if len(spectrum_data) > 0:
                old_x = np.linspace(0, 1, len(spectrum_data))
                new_x = np.linspace(0, 1, self.n_bars)
                spectrum_data = np.interp(new_x, old_x, spectrum_data)
                spectrum_data = np.clip(spectrum_data, 0, 1)
            else:
                spectrum_data = np.zeros(self.n_bars)

        for i, value in enumerate(spectrum_data):
            x = self.start_x + i * (self.bar_width + self.bar_gap)
            bar_height = int(value * self.bar_max_height)

            if bar_height < 2:
                continue

            # 计算渐变颜色
            color = self.theme.get_gradient_color(
                value,
                self.theme.colors.spectrum_low,
                self.theme.colors.spectrum_high
            )

            # 绘制圆角矩形柱
            draw.rounded_rectangle(
                [x, self.y - bar_height, x + self.bar_width, self.y],
                radius=self.bar_width // 2,
                fill=color
            )
