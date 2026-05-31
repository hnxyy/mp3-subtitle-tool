"""视频合成器 - 整合所有模块生成MP4（支持多进程并行渲染）"""

import os
import tempfile
from typing import Callable, Optional

import numpy as np
from PIL import Image, ImageDraw

from config import (
    DEFAULT_FPS, DEFAULT_HEIGHT, DEFAULT_WIDTH,
    INFO_AREA_X, INFO_AREA_Y,
    LYRICS_AREA_X, LYRICS_AREA_Y, LYRICS_AREA_W, LYRICS_AREA_H,
    VINYL_AREA_X, VINYL_AREA_Y, VINYL_SIZE,
)
from core.audio_analyzer import AudioAnalyzer
from core.info_renderer import InfoRenderer
from core.lrc_parser import LRCParser
from core.lyrics_renderer import LyricsRenderer
from core.spectrum_renderer import SpectrumRenderer
from core.theme_engine import ThemeManager
from core.vinyl_renderer import VinylRenderer


class VideoGenerator:
    """视频生成器"""

    def __init__(
        self,
        mp3_path: str,
        cover_path: str,
        lrc_path: Optional[str],
        title: str,
        artist: str,
        lyricist: str = "",
        composer: str = "",
        theme_name: str = "retro_wood",
        output_path: str = "output.mp4",
        width: int = DEFAULT_WIDTH,
        height: int = DEFAULT_HEIGHT,
        fps: int = DEFAULT_FPS,
    ):
        self.mp3_path = mp3_path
        self.cover_path = cover_path
        self.lrc_path = lrc_path
        self.title = title
        self.artist = artist
        self.lyricist = lyricist
        self.composer = composer
        self.theme_name = theme_name
        # 自动补全 .mp4 扩展名，避免 FFmpeg 无法识别输出格式
        if not output_path.lower().endswith(".mp4"):
            output_path += ".mp4"
        self.output_path = output_path
        self.width = width
        self.height = height
        self.fps = fps

        # 初始化主题
        self.theme = ThemeManager.get_theme(theme_name, width, height)

        # 初始化渲染器（使用新的居中布局参数）
        self.vinyl_renderer = VinylRenderer(
            self.theme, size=VINYL_SIZE, x=VINYL_AREA_X, y=VINYL_AREA_Y
        )
        self.info_renderer = InfoRenderer(
            self.theme, x=INFO_AREA_X, y=INFO_AREA_Y
        )
        self.lyrics_renderer = LyricsRenderer(
            self.theme, x=LYRICS_AREA_X, y=LYRICS_AREA_Y,
            width=LYRICS_AREA_W, height=LYRICS_AREA_H
        )
        # 预计算歌曲信息区域高度，动态调整歌词起始位置避免重叠
        tmp_img = Image.new("RGB", (1, 1))
        tmp_draw = ImageDraw.Draw(tmp_img)
        info_bottom = self.info_renderer.render(
            tmp_draw, self.title, self.artist, self.lyricist, self.composer
        )
        self.lyrics_renderer.y = max(LYRICS_AREA_Y, info_bottom + 40)

        # 频谱位置：位于唱片和歌词下方中间，偏右
        vinyl_right = VINYL_AREA_X + VINYL_SIZE + 40  # 唱片右侧
        lyrics_left = LYRICS_AREA_X  # 歌词左侧
        spectrum_center = (vinyl_right + lyrics_left) // 2 + 120  # 往右偏移
        spectrum_y = self.lyrics_renderer.y + self.lyrics_renderer.height + 80  # 往下留更多间距
        spectrum_y = min(spectrum_y, self.height - 80)  # 不低于底部 80px
        self.spectrum_renderer = SpectrumRenderer(
            self.theme, n_bars=72, y=spectrum_y, center_x=spectrum_center
        )

        # 加载歌词
        self.lyric_meta, self.lyric_lines = self._load_lyrics()

        # 加载封面
        self.cover_image = self._load_cover()

        # 分析音频
        self.audio_analyzer = AudioAnalyzer(mp3_path, fps=fps, n_bands=72)
        self.spectra = self.audio_analyzer.analyze()
        self.duration = self.audio_analyzer.duration

    def _load_lyrics(self):
        """加载歌词"""
        if self.lrc_path and os.path.exists(self.lrc_path):
            return LRCParser.parse_file(self.lrc_path)
        return LRCParser.parse("")

    def _load_cover(self):
        """加载封面图片"""
        try:
            if self.cover_path and os.path.exists(self.cover_path):
                return Image.open(self.cover_path).convert("RGB")
        except Exception:
            pass
        return None

    def _render_frame(self, time_sec: float) -> np.ndarray:
        """渲染单帧画面"""
        img = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)

        # 1. 绘制背景
        self.theme.draw_background(draw, img)

        # 2. 绘制唱片（左侧）
        label_text = self.title[:8].upper() if not self.cover_image else ""
        self.vinyl_renderer.render(img, time_sec, self.cover_image, label_text)

        # 3. 绘制歌曲信息（右侧上方）
        self.info_renderer.render(
            draw, self.title, self.artist, self.lyricist, self.composer
        )  # noqa: 返回值表示底部Y坐标，此处无需接收

        # 4. 绘制歌词（右侧下方）
        time_ms = int(time_sec * 1000)
        highlight_idx, visible = LRCParser.get_current_line(self.lyric_lines, time_ms)
        self.lyrics_renderer.render(draw, highlight_idx, visible)

        # 5. 绘制频谱（底部）
        frame_idx = int(time_sec * self.fps)
        spectrum = self.audio_analyzer.get_spectrum_at_frame(
            frame_idx, smoothing=0.3
        )
        self.spectrum_renderer.render(draw, spectrum)

        # 6. 绘制主题装饰
        self.theme.draw_decorations(draw, img)

        rgb_img = img.convert('RGB')
        return np.array(rgb_img)

    def generate(self, progress_callback: Optional[Callable[[int, int], None]] = None, n_workers: Optional[int] = None, tmpdir: Optional[str] = None, stop_event=None) -> str:
        """生成视频并返回输出路径

        Args:
            progress_callback: 可选的进度回调函数，接收 (current, total) 参数
            n_workers: 并行渲染进程数，默认使用 CPU 核心数 - 1
            tmpdir: 可选的外部临时目录路径，传入则使用外部目录，否则自动创建
            stop_event: 可选的 threading.Event，用于中断生成

        Returns:
            输出文件路径
        """
        import subprocess as sp
        import time as tm
        import multiprocessing as mp
        from concurrent.futures import ProcessPoolExecutor

        import math
        n_frames = math.ceil(self.duration * self.fps)
        start_time = tm.time()
        print(f"[开始] 总帧数:{n_frames}, 时长:{self.duration:.1f}s, 主题:{self.theme_name}")

        if n_workers is None:
            n_workers = max(1, mp.cpu_count() - 1)
        print(f"[配置] 使用 {n_workers} 个进程并行渲染")

        # 使用外部传入的临时目录，或自己创建
        own_tmpdir = tmpdir is None
        if tmpdir is None:
            tmpdir = tempfile.mkdtemp(prefix="mp3st_tmp_", dir=".")
        print(f"[渲染] 临时目录: {tmpdir}")

        def _render_single():
            """单进程顺序渲染"""
            for i in range(n_frames):
                if stop_event and stop_event.is_set():
                    raise InterruptedError("用户停止生成")
                time_sec = i / self.fps
                frame = self._render_frame(time_sec)
                frame_path = os.path.join(tmpdir, f"frame_{i:06d}.png")
                Image.fromarray(frame).save(frame_path)

                if (i + 1) % 30 == 0 or i == n_frames - 1:
                    progress = (i + 1) / n_frames * 100
                    elapsed = tm.time() - start_time
                    eta = elapsed / (i + 1) * (n_frames - i - 1) if i > 0 else 0
                    print(f"[渲染] {progress:.1f}% ({i+1}/{n_frames}) 已用:{elapsed:.1f}s 预计剩余:{eta:.1f}s")
                    if progress_callback:
                        progress_callback(i + 1, n_frames)

        try:
            if n_workers == 1:
                _render_single()
            else:
                # 多进程并行渲染
                _init_args = (
                    self.mp3_path, self.cover_path, self.lrc_path,
                    self.title, self.artist, self.lyricist, self.composer,
                    self.theme_name, self.width, self.height, self.fps, tmpdir
                )

                try:
                    completed = 0
                    with ProcessPoolExecutor(
                        max_workers=n_workers,
                        initializer=_init_worker,
                        initargs=(_init_args,)
                    ) as executor:
                        for i in executor.map(_render_frame_worker, range(n_frames)):
                            if stop_event and stop_event.is_set():
                                executor.shutdown(wait=False)
                                raise InterruptedError("用户停止生成")
                            completed += 1
                            if completed % 30 == 0 or completed == n_frames:
                                progress = completed / n_frames * 100
                                elapsed = tm.time() - start_time
                                eta = elapsed / completed * (n_frames - completed) if completed > 0 else 0
                                print(f"[渲染] {progress:.1f}% ({completed}/{n_frames}) 已用:{elapsed:.1f}s 预计剩余:{eta:.1f}s")
                                if progress_callback:
                                    progress_callback(completed, n_frames)
                except Exception as e:
                    print(f"[警告] 多进程渲染失败，降级为单进程: {e}")
                    _render_single()

            # 合成视频
            print("[合成] 调用 ffmpeg 合成视频...")
            cmd = [
                "ffmpeg",
                "-y",
                "-framerate", str(self.fps),
                "-i", os.path.join(tmpdir, "frame_%06d.png"),
                "-i", self.mp3_path,
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-shortest",
                self.output_path,
            ]
            print(f"[合成] 命令: {' '.join(cmd)}")
            creationflags = 0x08000000 if os.name == "nt" else 0
            result = sp.run(
                cmd,
                stdout=sp.PIPE,
                stderr=sp.PIPE,
                creationflags=creationflags,
            )
            print(f"[合成] ffmpeg 返回码: {result.returncode}")
            if result.returncode != 0:
                err = result.stderr.decode("utf-8", errors="ignore")
                print(f"[合成] ffmpeg 错误输出:\n{err}")
                raise RuntimeError(f"FFmpeg 合成失败 (code={result.returncode}): {err[:500]}")

        finally:
            # 只有自己创建的临时目录才删除；外部传入的由调用方管理
            if own_tmpdir and os.path.exists(tmpdir):
                import shutil
                shutil.rmtree(tmpdir, ignore_errors=True)
                print(f"[清理] 已删除临时目录: {tmpdir}")

        total_time = tm.time() - start_time
        total_min = total_time / 60.0
        print(f"[完成] 视频生成完成: {self.output_path}")
        print(f"[完成] 总耗时: {total_time:.1f}s ({total_min:.2f}min)")
        return self.output_path


# ============== 多进程工作函数（模块顶层，可被pickle序列化） ==============

_worker_generator: Optional[VideoGenerator] = None
_worker_tmpdir: str = "."


def _init_worker(init_args):
    """每个 worker 进程初始化时调用"""
    global _worker_generator, _worker_tmpdir
    (
        mp3_path, cover_path, lrc_path,
        title, artist, lyricist, composer,
        theme_name, width, height, fps, tmpdir
    ) = init_args
    _worker_tmpdir = tmpdir
    _worker_generator = VideoGenerator(
        mp3_path=mp3_path,
        cover_path=cover_path,
        lrc_path=lrc_path,
        title=title,
        artist=artist,
        lyricist=lyricist,
        composer=composer,
        theme_name=theme_name,
        width=width,
        height=height,
        fps=fps,
    )


def _render_frame_worker(i: int) -> int:
    """渲染单帧并保存到磁盘"""
    global _worker_generator, _worker_tmpdir
    time_sec = i / _worker_generator.fps
    frame = _worker_generator._render_frame(time_sec)

    frame_path = os.path.join(_worker_tmpdir, f"frame_{i:06d}.png")
    Image.fromarray(frame).save(frame_path)
    return i
