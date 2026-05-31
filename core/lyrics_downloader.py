"""歌词自动下载器"""

import re
import time
import urllib.parse
from typing import Optional

import requests


class LyricsDownloader:
    """自动搜索并下载LRC格式歌词"""

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://music.163.com/",
    }

    @classmethod
    def search_netease(cls, title: str, artist: str = "") -> Optional[str]:
        """从网易云音乐搜索歌词"""
        try:
            query = f"{title} {artist}".strip()
            search_url = "https://music.163.com/weapi/cloudsearch/get/web"

            # 简化的搜索逻辑：实际生产环境需要处理加密参数
            # 这里使用公开的搜索接口
            params = {
                "s": query,
                "type": 1,
                "offset": 0,
                "limit": 5,
            }

            resp = requests.post(
                search_url,
                data=params,
                headers=cls.HEADERS,
                timeout=10,
            )
            data = resp.json()

            if data.get("code") != 200:
                return None

            songs = data.get("result", {}).get("songs", [])
            if not songs:
                return None

            # 取第一首歌曲的歌词
            song_id = songs[0]["id"]
            return cls._get_netease_lyric(song_id)

        except Exception:
            return None

    @classmethod
    def _get_netease_lyric(cls, song_id: int) -> Optional[str]:
        """获取网易云音乐歌词"""
        try:
            url = f"https://music.163.com/api/song/lyric?id={song_id}&lv=1&kv=1&tv=-1"
            resp = requests.get(url, headers=cls.HEADERS, timeout=10)
            data = resp.json()

            # 优先获取LRC格式歌词
            lrc = data.get("lrc", {}).get("lyric", "")
            if lrc:
                return lrc

            # 回退到纯文本歌词
            txt = data.get("txt", {}).get("lyric", "")
            if txt:
                return txt

            return None
        except Exception:
            return None

    @classmethod
    def search_kugou(cls, title: str, artist: str = "") -> Optional[str]:
        """从酷狗音乐搜索歌词（备用源）"""
        try:
            query = urllib.parse.quote(f"{title} {artist}".strip())
            search_url = f"https://mobiles.kugou.com/api/v3/search/song?keyword={query}&page=1&pagesize=5"

            resp = requests.get(search_url, headers=cls.HEADERS, timeout=10)
            data = resp.json()

            if data.get("status") != 1:
                return None

            songs = data.get("data", {}).get("info", [])
            if not songs:
                return None

            song = songs[0]
            hash_val = song.get("hash", "")
            album_id = song.get("album_id", "")

            if not hash_val:
                return None

            lyric_url = f"https://krcs.kugou.com/search?ver=1&man=yes&client=mobi&keyword=&duration=&hash={hash_val}&album_id={album_id}"
            resp = requests.get(lyric_url, headers=cls.HEADERS, timeout=10)
            lyric_data = resp.json()

            candidates = lyric_data.get("candidates", [])
            if not candidates:
                return None

            access_key = candidates[0].get("accesskey", "")
            id_val = candidates[0].get("id", "")

            if not access_key or not id_val:
                return None

            download_url = f"https://lyrics.kugou.com/download?ver=1&client=pc&id={id_val}&accesskey={access_key}&fmt=lrc&charset=utf8"
            resp = requests.get(download_url, headers=cls.HEADERS, timeout=10)
            dl_data = resp.json()

            content = dl_data.get("content", "")
            if content:
                import base64
                try:
                    return base64.b64decode(content).decode("utf-8")
                except Exception:
                    return content

            return None
        except Exception:
            return None

    @classmethod
    def download(cls, title: str, artist: str = "") -> Optional[str]:
        """尝试多个源下载歌词

        Args:
            title: 歌曲名
            artist: 艺术家名（可选）

        Returns:
            LRC格式歌词文本，或None表示未找到
        """
        sources = [
            ("netease", cls.search_netease),
            ("kugou", cls.search_kugou),
        ]

        for name, func in sources:
            try:
                result = func(title, artist)
                if result:
                    # 简单验证是否是LRC格式
                    if re.search(r'\[\d{2}:\d{2}', result):
                        return result
                    # 尝试包装成LRC
                    return cls._wrap_as_lrc(result)
            except Exception:
                continue
            time.sleep(0.5)

        return None

    @staticmethod
    def _wrap_as_lrc(text: str) -> str:
        """将纯文本歌词简单包装为LRC格式（无时间戳）"""
        lines = text.strip().split('\n')
        result = []
        for i, line in enumerate(lines):
            if line.strip():
                # 使用伪时间戳占位
                result.append(f"[00:00.{i:02d}]{line.strip()}")
        return '\n'.join(result)
