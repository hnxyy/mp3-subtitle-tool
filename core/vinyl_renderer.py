"""黑胶唱片渲染器 - 含旋转动画、唱针臂、高光效果"""

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from config import get_font_path, VINYL_AREA_X, VINYL_AREA_Y
from core.theme_engine import BaseTheme


class VinylRenderer:
    """黑胶唱片渲染器"""

    def __init__(self, theme: BaseTheme, size: int = 520, x: int = None, y: int = None):
        self.theme = theme
        self.size = size
        self.pad_size = size + 40
        self.center = size // 2
        self.label_radius = size // 4
        self.x = x if x is not None else VINYL_AREA_X
        self.y = y if y is not None else VINYL_AREA_Y
        self._vinyl_base = None
        self._arm_img = None

    def _create_vinyl_base(self) -> Image.Image:
        """创建黑胶唱片基础纹理（含沟槽）"""
        if self._vinyl_base is not None:
            return self._vinyl_base.copy()

        img = Image.new('RGBA', (self.size, self.size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        cx, cy = self.center, self.center
        r = self.size // 2 - 2

        # 底色
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=self.theme.colors.vinyl_base)

        # 沟槽纹理（同心圆）
        groove_color = self.theme.colors.vinyl_groove
        for i in range(20, r - self.label_radius, 3):
            alpha = int(80 + 40 * math.sin(i * 0.1))
            color = (*groove_color[:3], alpha)
            overlay = Image.new('RGBA', (self.size, self.size), (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)
            overlay_draw.ellipse([cx - i, cy - i, cx + i, cy + i], outline=color, width=1)
            img = Image.alpha_composite(img, overlay)
            draw = ImageDraw.Draw(img)

        # 高光反射（弧形）
        highlight = Image.new('RGBA', (self.size, self.size), (0, 0, 0, 0))
        highlight_draw = ImageDraw.Draw(highlight)
        highlight_draw.arc(
            [cx - r + 30, cy - r + 30, cx + r - 30, cy + r - 30],
            start=45, end=135,
            fill=(255, 255, 255, 40), width=20
        )
        img = Image.alpha_composite(img, highlight)

        self._vinyl_base = img.copy()
        return img

    def _create_label(self, cover_image: Image.Image = None, label_text: str = "") -> Image.Image:
        """创建唱片中心标签"""
        label_size = self.label_radius * 2
        img = Image.new('RGBA', (label_size, label_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        cx, cy = self.label_radius, self.label_radius
        r = self.label_radius - 2

        # 外圈边框
        border_color = self.theme.colors.vinyl_label_border
        draw.ellipse([0, 0, label_size, label_size], fill=(30, 30, 30, 255))
        draw.ellipse([2, 2, label_size - 2, label_size - 2], outline=border_color, width=2)

        if cover_image:
            # 裁剪封面图为圆形
            cover = cover_image.copy().resize((label_size - 8, label_size - 8))
            mask = Image.new('L', (label_size - 8, label_size - 8), 0)
            mask_draw = ImageDraw.Draw(mask)
            mask_draw.ellipse([0, 0, label_size - 8, label_size - 8], fill=255)

            cover_circle = Image.new('RGBA', (label_size, label_size), (0, 0, 0, 0))
            cover_circle.paste(cover, (4, 4), mask)
            img = Image.alpha_composite(img, cover_circle)
        elif label_text:
            font = self._load_font(self.label_radius // 2)
            bbox = draw.textbbox((0, 0), label_text, font=font)
            text_w = bbox[2] - bbox[0]
            text_h = bbox[3] - bbox[1]
            tx = cx - text_w // 2
            ty = cy - text_h // 2
            draw.text((tx, ty), label_text, font=font, fill=(220, 220, 220, 255))

        # 中心孔
        hole_r = 4
        draw.ellipse([cx - hole_r, cy - hole_r, cx + hole_r, cy + hole_r], fill=(10, 10, 10, 255))

        return img

    def _create_arm(self) -> Image.Image:
        """创建唱针臂图像"""
        if self._arm_img is not None:
            return self._arm_img.copy()

        arm_w, arm_h = 200, 300
        img = Image.new('RGBA', (arm_w, arm_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # 支点
        draw.ellipse([arm_w - 30, 10, arm_w - 10, 30], fill=(80, 80, 80, 255))
        draw.ellipse([arm_w - 24, 16, arm_w - 16, 24], fill=(40, 40, 40, 255))

        # 臂杆
        draw.line([(arm_w - 20, 20), (20, arm_h - 40)], fill=(50, 50, 50, 255), width=6)

        # 唱头
        draw.ellipse([10, arm_h - 50, 30, arm_h - 30], fill=(30, 30, 30, 255))
        draw.rectangle([18, arm_h - 30, 22, arm_h - 20], fill=(20, 20, 20, 255))

        self._arm_img = img.copy()
        return img

    def render(self, canvas: Image.Image, time_sec: float,
               cover_image: Image.Image = None, label_text: str = "") -> None:
        """渲染唱片到画布

        Args:
            canvas: 目标画布
            time_sec: 当前播放时间（秒）
            cover_image: 封面图片（可选）
            label_text: 标签文字（当无封面时使用）
        """
        # 计算旋转角度（约1.5转/分钟）
        rotation_deg = (time_sec * 1.5 * 360) % 360

        # 绘制垫板（圆角方形）
        pad_x = self.x + (self.pad_size - self.size) // 2
        pad_y = self.y + (self.pad_size - self.size) // 2
        pad_draw = ImageDraw.Draw(canvas)
        r = 20  # 圆角半径
        pad_draw.rounded_rectangle(
            [pad_x, pad_y, pad_x + self.pad_size, pad_y + self.pad_size],
            radius=r,
            fill=self.theme.colors.pad_color
        )

        # 唱片位置（在垫板内居中）
        pad_offset = (self.pad_size - self.size) // 2
        vinyl_x = pad_x + pad_offset
        vinyl_y = pad_y + pad_offset

        # 创建并旋转标签
        label = self._create_label(cover_image, label_text)
        rotated_label = label.rotate(-rotation_deg, resample=Image.BICUBIC, expand=False)

        # 合成唱片
        vinyl = self._create_vinyl_base()
        vinyl_with_label = vinyl.copy()

        # 将旋转后的标签粘贴到唱片中心
        label_pos = (
            self.center - self.label_radius,
            self.center - self.label_radius
        )
        vinyl_with_label.paste(rotated_label, label_pos, rotated_label)

        # 粘贴唱片到画布
        canvas.paste(vinyl_with_label, (vinyl_x, vinyl_y), vinyl_with_label)

        # 绘制唱针臂
        arm = self._create_arm()
        canvas.paste(arm, (vinyl_x + self.size - 80, vinyl_y - 40), arm)

    def _load_font(self, size: int) -> ImageFont.FreeTypeFont:
        path = get_font_path(bold=False)
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            return ImageFont.load_default()
