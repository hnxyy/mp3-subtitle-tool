"""LRC歌词解析器"""

import re
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass
class LyricLine:
    """单行歌词"""
    time_ms: int
    text: str


@dataclass
class LyricMeta:
    """LRC元数据"""
    title: str = ""
    artist: str = ""
    album: str = ""
    lyricist: str = ""
    composer: str = ""


class LRCParser:
    """LRC格式歌词解析器"""

    TIME_PATTERN = re.compile(r'\[(\d{2}):(\d{2}\.?\d*)\](.*)')
    META_PATTERN = re.compile(r'\[([a-zA-Z]+):(.+)\]')

    @staticmethod
    def time_to_ms(minutes: int, seconds: float) -> int:
        """将分:秒转换为毫秒"""
        return int((minutes * 60 + seconds) * 1000)

    @classmethod
    def parse(cls, content: str) -> Tuple[LyricMeta, List[LyricLine]]:
        """解析LRC内容

        Args:
            content: LRC文件内容

        Returns:
            (元数据, 按时间排序的歌词列表)
        """
        meta = LyricMeta()
        lines = []

        for raw_line in content.split('\n'):
            raw_line = raw_line.strip()
            if not raw_line:
                continue

            # 解析元数据标签 [ar:xxx], [ti:xxx] 等
            meta_match = cls.META_PATTERN.match(raw_line)
            if meta_match:
                key, value = meta_match.group(1).lower(), meta_match.group(2).strip()
                if key == 'ti':
                    meta.title = value
                elif key == 'ar':
                    meta.artist = value
                elif key == 'al':
                    meta.album = value
                elif key == 'by':
                    meta.lyricist = value
                continue

            # 解析时间标签 [mm:ss.xx]
            time_matches = cls.TIME_PATTERN.findall(raw_line)
            if time_matches:
                # 取最后一个时间标签作为时间，前面的是文本
                text = raw_line
                for m in time_matches:
                    text = text.replace(f'[{m[0]}:{m[1]}]', '')
                text = text.strip()

                for m in time_matches:
                    minutes = int(m[0])
                    seconds = float(m[1])
                    time_ms = cls.time_to_ms(minutes, seconds)
                    lines.append(LyricLine(time_ms=time_ms, text=text))

        # 按时间排序
        lines.sort(key=lambda x: x.time_ms)
        return meta, lines

    @classmethod
    def parse_file(cls, filepath: str) -> Tuple[LyricMeta, List[LyricLine]]:
        """从文件解析LRC（自动检测编码：UTF-8-SIG → UTF-8 → GBK）"""
        raw = None
        # 先尝试 utf-8-sig（处理带 BOM 的 UTF-8 文件）
        for enc in ("utf-8-sig", "utf-8", "gbk", "gb2312", "gb18030"):
            try:
                with open(filepath, "r", encoding=enc) as f:
                    raw = f.read()
                break
            except UnicodeDecodeError:
                continue
        if raw is None:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                raw = f.read()
        # 移除可能残留的 BOM 字符
        if raw and raw.startswith("﻿"):
            raw = raw[1:]
        return cls.parse(raw)

    @staticmethod
    def get_current_line(lines: List[LyricLine], time_ms: int) -> Tuple[int, List[LyricLine]]:
        """获取当前时间对应的歌词状态

        Args:
            lines: 歌词列表
            time_ms: 当前时间（毫秒）

        Returns:
            (当前高亮行索引, 可见行列表)
        """
        if not lines:
            return -1, []

        # 找到当前应该高亮的行
        current_idx = 0
        for i, line in enumerate(lines):
            if line.time_ms <= time_ms:
                current_idx = i
            else:
                break

        # 返回可见范围（当前行前后各几行）
        visible_count = 7
        half = visible_count // 2
        start = max(0, current_idx - half)
        end = min(len(lines), start + visible_count)
        start = max(0, end - visible_count)

        visible = lines[start:end]
        highlight_idx = current_idx - start

        return highlight_idx, visible
