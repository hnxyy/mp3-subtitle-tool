"""全局配置与默认参数"""

import os

# 视频默认参数
DEFAULT_WIDTH = 1920
DEFAULT_HEIGHT = 1080
DEFAULT_FPS = 30
DEFAULT_DURATION = None  # 自动从音频获取

# 输出编码
VIDEO_CODEC = "libx264"
AUDIO_CODEC = "aac"

# 布局参数（基于1920x1080）
MARGIN = 40
VINYL_AREA_X = 240
VINYL_AREA_Y = 240
VINYL_SIZE = 400

INFO_AREA_X = 840
INFO_AREA_Y = 160
INFO_AREA_W = 1000

LYRICS_AREA_X = 840
LYRICS_AREA_Y = 340
LYRICS_AREA_W = 1000
LYRICS_AREA_H = 480

SPECTRUM_AREA_Y = 900
SPECTRUM_AREA_H = 120
SPECTRUM_BAR_COUNT = 72
SPECTRUM_BAR_WIDTH = 8
SPECTRUM_BAR_GAP = 3

# 字体配置（优先使用本地字体，回退到系统默认）
FONT_DIR = os.path.join(os.path.dirname(__file__), "assets", "fonts")
DEFAULT_FONT = "NotoSansCJK-Regular.ttc"
DEFAULT_FONT_BOLD = "NotoSansCJK-Bold.ttc"
FALLBACK_FONTS = [
    "C:/Windows/Fonts/msyh.ttc",      # 微软雅黑
    "C:/Windows/Fonts/simsun.ttc",    # 宋体
    "C:/Windows/Fonts/simhei.ttf",    # 黑体
]

def get_font_path(bold=False):
    """获取可用的字体路径"""
    preferred = os.path.join(FONT_DIR, DEFAULT_FONT_BOLD if bold else DEFAULT_FONT)
    if os.path.exists(preferred):
        return preferred
    for path in FALLBACK_FONTS:
        if os.path.exists(path):
            return path
    return None

# 主题列表
THEMES = ["retro_wood", "cyberpunk", "minimal_white", "vinyl_jazz", "tape_deck"]
DEFAULT_THEME = "retro_wood"

# 音频分析参数
SPECTRUM_N_BANDS = SPECTRUM_BAR_COUNT
SPECTRUM_SMOOTHING = 0.3  # 平滑系数

# 歌词下载配置
LYRICS_SOURCES = [
    "netease",   # 网易云音乐
    "kugou",     # 酷狗
    "qq",        # QQ音乐
]
