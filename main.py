#!/usr/bin/env python3
"""MP3歌词视频生成器 - CLI入口"""

import argparse
import multiprocessing
import os
import sys

from config import DEFAULT_FPS, DEFAULT_HEIGHT, DEFAULT_WIDTH, THEMES, DEFAULT_THEME
from core.lyrics_downloader import LyricsDownloader
from core.video_generator import VideoGenerator
_DEFAULT_WORKERS = max(1, multiprocessing.cpu_count() - 1)

# 显式导入所有主题以确保注册
import themes.retro_wood
import themes.cyberpunk
import themes.minimal_white
import themes.vinyl_jazz
import themes.tape_deck


def parse_args():
    parser = argparse.ArgumentParser(
        description="将MP3、LRC歌词和封面图合成为精美MP4视频"
    )
    parser.add_argument("--mp3", required=True, help="MP3音频文件路径")
    parser.add_argument("--cover", required=True, help="封面图片路径")
    parser.add_argument("--lrc", default=None, help="LRC歌词文件路径（可选，省略则自动下载）")
    parser.add_argument("--title", required=True, help="歌曲名")
    parser.add_argument("--artist", default="", help="艺术家")
    parser.add_argument("--lyricist", default="", help="作词")
    parser.add_argument("--composer", default="", help="作曲")
    parser.add_argument(
        "--theme",
        default=DEFAULT_THEME,
        choices=THEMES,
        help=f"视觉主题 (默认: {DEFAULT_THEME})"
    )
    parser.add_argument("--output", default="output.mp4", help="输出文件路径 (默认: output.mp4)")
    parser.add_argument("--width", type=int, default=DEFAULT_WIDTH, help=f"视频宽度 (默认: {DEFAULT_WIDTH})")
    parser.add_argument("--height", type=int, default=DEFAULT_HEIGHT, help=f"视频高度 (默认: {DEFAULT_HEIGHT})")
    parser.add_argument("--fps", type=int, default=DEFAULT_FPS, help=f"视频帧率 (默认: {DEFAULT_FPS})")
    parser.add_argument("--workers", type=int, default=_DEFAULT_WORKERS, help=f"并行渲染进程数 (默认: {_DEFAULT_WORKERS}, 系统核心数-1)")
    parser.add_argument("--no-download", action="store_true", help="禁止自动下载歌词")

    return parser.parse_args()


def main():
    args = parse_args()

    # 验证输入文件
    if not os.path.exists(args.mp3):
        print(f"错误: MP3文件不存在: {args.mp3}")
        sys.exit(1)
    if not os.path.exists(args.cover):
        print(f"错误: 封面图片不存在: {args.cover}")
        sys.exit(1)

    lrc_path = args.lrc

    # 自动下载歌词
    if not lrc_path and not args.no_download:
        print(f"正在搜索歌词: {args.title} - {args.artist}")
        lyrics = LyricsDownloader.download(args.title, args.artist)
        if lyrics:
            lrc_path = "auto_downloaded.lrc"
            with open(lrc_path, "w", encoding="utf-8") as f:
                f.write(lyrics)
            print(f"歌词已自动下载: {lrc_path}")
        else:
            print("警告: 未找到歌词，将生成无歌词视频")

    # 生成视频
    generator = VideoGenerator(
        mp3_path=args.mp3,
        cover_path=args.cover,
        lrc_path=lrc_path,
        title=args.title,
        artist=args.artist,
        lyricist=args.lyricist,
        composer=args.composer,
        theme_name=args.theme,
        output_path=args.output,
        width=args.width,
        height=args.height,
        fps=args.fps,
    )

    generator.generate(n_workers=args.workers)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
