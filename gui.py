#!/usr/bin/env python3
"""MP3歌词视频生成器 - GUI界面"""

import os
import shutil
import sys
import tempfile
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from config import DEFAULT_FPS, DEFAULT_THEME, THEMES
from core.lyrics_downloader import LyricsDownloader
from core.theme_engine import ThemeManager
from core.video_generator import VideoGenerator

# 显式导入所有主题以确保注册
import themes.retro_wood
import themes.cyberpunk
import themes.minimal_white
import themes.vinyl_jazz
import themes.tape_deck

# 主题中文映射
THEME_LABELS = {
    "retro_wood": "复古木纹",
    "cyberpunk": "赛博朋克",
    "minimal_white": "极简白",
    "vinyl_jazz": "黑胶爵士",
    "tape_deck": "磁带机",
}
THEME_LABELS_REV = {v: k for k, v in THEME_LABELS.items()}
THEME_NAMES_CN = [THEME_LABELS[t] for t in THEMES]


class ModernTheme:
    """自定义现代配色"""
    BG = "#1e1e2e"
    BG_SECONDARY = "#252535"
    FG = "#cdd6f4"
    FG_SECONDARY = "#a6adc8"
    ACCENT = "#eba0ac"
    ACCENT_HOVER = "#f38ba8"
    SUCCESS = "#a6e3a1"
    BORDER = "#45475a"
    INPUT_BG = "#313244"


class MP3VideoGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("🎵 MP3 歌词视频生成器")
        self.root.geometry("800x700")
        self.root.configure(bg=ModernTheme.BG)
        self.root.resizable(False, False)

        # 窗口居中
        self._center_window()

        # 样式
        self._setup_styles()

        # 构建UI
        self._build_ui()

        # 状态
        self.is_generating = False

    def _center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        # 全局
        style.configure("TFrame", background=ModernTheme.BG)
        style.configure("TLabel", background=ModernTheme.BG, foreground=ModernTheme.FG, font=("Microsoft YaHei", 11))

        # Combobox 样式（输入框 + 下拉列表）
        style.configure(
            "TCombobox",
            fieldbackground=ModernTheme.INPUT_BG,
            background=ModernTheme.INPUT_BG,
            foreground=ModernTheme.FG,
            arrowcolor=ModernTheme.FG,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", ModernTheme.INPUT_BG), ("disabled", ModernTheme.BG_SECONDARY)],
            selectbackground=[("readonly", ModernTheme.ACCENT)],
            selectforeground=[("readonly", "white")],
        )

        # 下拉列表（Listbox）颜色 — 通过 option_add 全局设置
        self.root.option_add("*TCombobox*Listbox.background", ModernTheme.INPUT_BG)
        self.root.option_add("*TCombobox*Listbox.foreground", ModernTheme.FG)
        self.root.option_add("*TCombobox*Listbox.selectBackground", ModernTheme.ACCENT)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "white")

        # 输入框
        style.configure("TEntry", fieldbackground=ModernTheme.INPUT_BG, foreground=ModernTheme.FG, insertcolor=ModernTheme.FG)

        # 按钮
        style.configure(
            "Accent.TButton",
            background=ModernTheme.ACCENT,
            foreground="white",
            font=("Microsoft YaHei", 12, "bold"),
            padding=8,
        )
        style.map(
            "Accent.TButton",
            background=[("active", ModernTheme.ACCENT_HOVER), ("pressed", ModernTheme.ACCENT)],
            foreground=[("active", "white")],
        )

        style.configure(
            "Browse.TButton",
            background=ModernTheme.BG_SECONDARY,
            foreground=ModernTheme.FG,
            font=("Microsoft YaHei", 10),
            padding=4,
        )
        style.map(
            "Browse.TButton",
            background=[("active", ModernTheme.BORDER)],
        )

    def _build_ui(self):
        # 主容器
        main = ttk.Frame(self.root, padding="24 20 24 20")
        main.pack(fill=tk.BOTH, expand=True)
        main.configure(style="TFrame")

        # ===== 标题 =====
        title_frame = tk.Frame(main, bg=ModernTheme.BG)
        title_frame.pack(fill=tk.X, pady=(0, 16))

        tk.Label(
            title_frame,
            text="🎵 MP3 歌词视频生成器",
            bg=ModernTheme.BG,
            fg=ModernTheme.FG,
            font=("Microsoft YaHei", 18, "bold"),
        ).pack(anchor=tk.W)

        tk.Label(
            title_frame,
            text="将 MP3、封面、歌词合成为精美 MP4 视频",
            bg=ModernTheme.BG,
            fg=ModernTheme.FG_SECONDARY,
            font=("Microsoft YaHei", 10),
        ).pack(anchor=tk.W, pady=(4, 0))

        # ===== 文件选择区 =====
        file_frame = tk.LabelFrame(
            main,
            text=" 文件选择 ",
            bg=ModernTheme.BG,
            fg=ModernTheme.FG_SECONDARY,
            font=("Microsoft YaHei", 10),
            bd=1,
            relief=tk.SOLID,
            highlightbackground=ModernTheme.BORDER,
            highlightthickness=1,
        )
        file_frame.pack(fill=tk.X, pady=(0, 12))

        # MP3
        row_mp3 = tk.Frame(file_frame, bg=ModernTheme.BG)
        row_mp3.pack(fill=tk.X, padx=12, pady=6)
        tk.Label(row_mp3, text="MP3 音频", bg=ModernTheme.BG, fg=ModernTheme.FG, font=("Microsoft YaHei", 11), width=10, anchor=tk.W).pack(side=tk.LEFT)
        self.entry_mp3 = tk.Entry(row_mp3, bg=ModernTheme.INPUT_BG, fg=ModernTheme.FG, insertbackground=ModernTheme.FG, relief=tk.FLAT, font=("Microsoft YaHei", 10))
        self.entry_mp3.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 8), ipady=4)
        ttk.Button(row_mp3, text="浏览", command=lambda: self._browse_file(self.entry_mp3, [("MP3", "*.mp3")]), style="Browse.TButton").pack(side=tk.RIGHT)

        # 封面
        row_cover = tk.Frame(file_frame, bg=ModernTheme.BG)
        row_cover.pack(fill=tk.X, padx=12, pady=6)
        tk.Label(row_cover, text="封面图片", bg=ModernTheme.BG, fg=ModernTheme.FG, font=("Microsoft YaHei", 11), width=10, anchor=tk.W).pack(side=tk.LEFT)
        self.entry_cover = tk.Entry(row_cover, bg=ModernTheme.INPUT_BG, fg=ModernTheme.FG, insertbackground=ModernTheme.FG, relief=tk.FLAT, font=("Microsoft YaHei", 10))
        self.entry_cover.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 8), ipady=4)
        ttk.Button(row_cover, text="浏览", command=lambda: self._browse_file(self.entry_cover, [("图片", "*.jpg;*.jpeg;*.png")]), style="Browse.TButton").pack(side=tk.RIGHT)

        # LRC
        row_lrc = tk.Frame(file_frame, bg=ModernTheme.BG)
        row_lrc.pack(fill=tk.X, padx=12, pady=6)
        tk.Label(row_lrc, text="LRC 歌词", bg=ModernTheme.BG, fg=ModernTheme.FG, font=("Microsoft YaHei", 11), width=10, anchor=tk.W).pack(side=tk.LEFT)
        self.entry_lrc = tk.Entry(row_lrc, bg=ModernTheme.INPUT_BG, fg=ModernTheme.FG, insertbackground=ModernTheme.FG, relief=tk.FLAT, font=("Microsoft YaHei", 10))
        self.entry_lrc.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 8), ipady=4)
        ttk.Button(row_lrc, text="浏览", command=lambda: self._browse_file(self.entry_lrc, [("LRC", "*.lrc")]), style="Browse.TButton").pack(side=tk.RIGHT)

        # 输出
        row_out = tk.Frame(file_frame, bg=ModernTheme.BG)
        row_out.pack(fill=tk.X, padx=12, pady=6)
        tk.Label(row_out, text="输出路径", bg=ModernTheme.BG, fg=ModernTheme.FG, font=("Microsoft YaHei", 11), width=10, anchor=tk.W).pack(side=tk.LEFT)
        self.entry_output = tk.Entry(row_out, bg=ModernTheme.INPUT_BG, fg=ModernTheme.FG, insertbackground=ModernTheme.FG, relief=tk.FLAT, font=("Microsoft YaHei", 10))
        self.entry_output.insert(0, "output.mp4")
        self.entry_output.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 8), ipady=4)
        ttk.Button(row_out, text="浏览", command=self._browse_save, style="Browse.TButton").pack(side=tk.RIGHT)

        # ===== 歌曲信息区 =====
        info_frame = tk.LabelFrame(
            main,
            text=" 歌曲信息 ",
            bg=ModernTheme.BG,
            fg=ModernTheme.FG_SECONDARY,
            font=("Microsoft YaHei", 10),
            bd=1,
            relief=tk.SOLID,
            highlightbackground=ModernTheme.BORDER,
            highlightthickness=1,
        )
        info_frame.pack(fill=tk.X, pady=(0, 12))

        # 第一行：歌名 + 作者
        row1 = tk.Frame(info_frame, bg=ModernTheme.BG)
        row1.pack(fill=tk.X, padx=12, pady=(8, 4))

        tk.Label(row1, text="歌名", bg=ModernTheme.BG, fg=ModernTheme.FG, font=("Microsoft YaHei", 11), width=6, anchor=tk.W).pack(side=tk.LEFT)
        self.entry_title = tk.Entry(row1, bg=ModernTheme.INPUT_BG, fg=ModernTheme.FG, insertbackground=ModernTheme.FG, relief=tk.FLAT, font=("Microsoft YaHei", 10))
        self.entry_title.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 12), ipady=4)

        tk.Label(row1, text="作者", bg=ModernTheme.BG, fg=ModernTheme.FG, font=("Microsoft YaHei", 11), width=6, anchor=tk.W).pack(side=tk.LEFT)
        self.entry_artist = tk.Entry(row1, bg=ModernTheme.INPUT_BG, fg=ModernTheme.FG, insertbackground=ModernTheme.FG, relief=tk.FLAT, font=("Microsoft YaHei", 10))
        self.entry_artist.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 0), ipady=4)

        # 第二行：作词 + 作曲
        row2 = tk.Frame(info_frame, bg=ModernTheme.BG)
        row2.pack(fill=tk.X, padx=12, pady=(4, 8))

        tk.Label(row2, text="作词", bg=ModernTheme.BG, fg=ModernTheme.FG, font=("Microsoft YaHei", 11), width=6, anchor=tk.W).pack(side=tk.LEFT)
        self.entry_lyricist = tk.Entry(row2, bg=ModernTheme.INPUT_BG, fg=ModernTheme.FG, insertbackground=ModernTheme.FG, relief=tk.FLAT, font=("Microsoft YaHei", 10))
        self.entry_lyricist.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 12), ipady=4)

        tk.Label(row2, text="作曲", bg=ModernTheme.BG, fg=ModernTheme.FG, font=("Microsoft YaHei", 11), width=6, anchor=tk.W).pack(side=tk.LEFT)
        self.entry_composer = tk.Entry(row2, bg=ModernTheme.INPUT_BG, fg=ModernTheme.FG, insertbackground=ModernTheme.FG, relief=tk.FLAT, font=("Microsoft YaHei", 10))
        self.entry_composer.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 0), ipady=4)

        # ===== 主题选择 + 生成按钮 =====
        bottom_frame = tk.Frame(main, bg=ModernTheme.BG)
        bottom_frame.pack(fill=tk.X, pady=(4, 0))

        # 左侧：主题选择
        theme_frame = tk.Frame(bottom_frame, bg=ModernTheme.BG)
        theme_frame.pack(side=tk.LEFT)

        tk.Label(theme_frame, text="主题", bg=ModernTheme.BG, fg=ModernTheme.FG_SECONDARY, font=("Microsoft YaHei", 11)).pack(side=tk.LEFT)
        self.combo_theme = ttk.Combobox(
            theme_frame,
            values=THEME_NAMES_CN,
            state="readonly",
            width=14,
            font=("Microsoft YaHei", 10),
        )
        self.combo_theme.set(THEME_LABELS[DEFAULT_THEME])
        self.combo_theme.pack(side=tk.LEFT, padx=(8, 0))

        # 核心数选择
        import multiprocessing as _mp
        _default_workers = max(1, _mp.cpu_count() - 1)
        workers_frame = tk.Frame(bottom_frame, bg=ModernTheme.BG)
        workers_frame.pack(side=tk.LEFT, padx=(24, 0))
        tk.Label(workers_frame, text="核心数", bg=ModernTheme.BG, fg=ModernTheme.FG_SECONDARY, font=("Microsoft YaHei", 11)).pack(side=tk.LEFT)
        self.spin_workers = tk.Spinbox(
            workers_frame,
            from_=1,
            to=_mp.cpu_count() * 2,
            width=6,
            bg=ModernTheme.INPUT_BG,
            fg=ModernTheme.FG,
            insertbackground=ModernTheme.FG,
            relief=tk.FLAT,
            font=("Microsoft YaHei", 10),
            justify=tk.CENTER,
        )
        self.spin_workers.delete(0, tk.END)
        self.spin_workers.insert(0, str(_default_workers))
        self.spin_workers.pack(side=tk.LEFT, padx=(8, 0))

        # 右侧：停止按钮（生成中启用）
        self.btn_stop = ttk.Button(
            bottom_frame,
            text="⏹ 停止生成",
            command=self._on_stop,
            state=tk.DISABLED,
            style="Browse.TButton",
        )
        self.btn_stop.pack(side=tk.RIGHT, padx=(0, 8))

        # 右侧：生成按钮
        self.btn_generate = ttk.Button(
            bottom_frame,
            text="🎬 生成视频",
            command=self._on_generate,
            style="Accent.TButton",
        )
        self.btn_generate.pack(side=tk.RIGHT)

        # 停止事件
        self.stop_event = threading.Event()

        # ===== 进度条 + 日志 =====
        self.progress = ttk.Progressbar(main, orient=tk.HORIZONTAL, mode="determinate", length=100)
        self.progress.pack(fill=tk.X, pady=(16, 8))

        # 日志区域
        self.log_text = tk.Text(
            main,
            height=18,
            bg=ModernTheme.BG_SECONDARY,
            fg=ModernTheme.FG_SECONDARY,
            relief=tk.FLAT,
            font=("Consolas", 9),
            state=tk.DISABLED,
            wrap=tk.WORD,
            padx=8,
            pady=6,
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def _browse_file(self, entry: tk.Entry, filetypes: list):
        path = filedialog.askopenfilename(filetypes=filetypes)
        if path:
            entry.delete(0, tk.END)
            entry.insert(0, path)

    def _browse_save(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".mp4",
            filetypes=[("MP4", "*.mp4")],
        )
        if path:
            self.entry_output.delete(0, tk.END)
            self.entry_output.insert(0, path)

    def _log(self, message: str):
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _validate(self) -> bool:
        mp3 = self.entry_mp3.get().strip()
        cover = self.entry_cover.get().strip()
        title = self.entry_title.get().strip()

        if not mp3 or not os.path.exists(mp3):
            messagebox.showerror("错误", "请选择有效的 MP3 音频文件")
            return False
        if not cover or not os.path.exists(cover):
            messagebox.showerror("错误", "请选择有效的封面图片")
            return False
        if not title:
            messagebox.showerror("错误", "请输入歌曲名")
            return False

        return True

    def _on_generate(self):
        if self.is_generating:
            return

        if not self._validate():
            return

        # 获取参数
        mp3 = self.entry_mp3.get().strip()
        cover = self.entry_cover.get().strip()
        lrc = self.entry_lrc.get().strip() or None
        title = self.entry_title.get().strip()
        artist = self.entry_artist.get().strip()
        lyricist = self.entry_lyricist.get().strip()
        composer = self.entry_composer.get().strip()
        theme = THEME_LABELS_REV.get(self.combo_theme.get(), DEFAULT_THEME)
        output = self.entry_output.get().strip() or "output.mp4"
        try:
            n_workers = int(self.spin_workers.get())
        except ValueError:
            n_workers = max(1, mp.cpu_count() - 1)

        self.is_generating = True
        self.stop_event.clear()
        self.btn_generate.configure(state=tk.DISABLED, text="生成中...")
        self.btn_stop.configure(state=tk.NORMAL)
        self.progress["value"] = 0
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.configure(state=tk.DISABLED)

        # 在后台线程执行生成
        thread = threading.Thread(
            target=self._generate_task,
            args=(mp3, cover, lrc, title, artist, lyricist, composer, theme, output, n_workers),
            daemon=True,
        )
        thread.start()

    def _on_stop(self):
        if not self.is_generating:
            return
        self._log("⏹ 正在停止生成...")
        self.stop_event.set()
        self.btn_stop.configure(state=tk.DISABLED)

    def _resolve_media_path(self, path: str, tmpdir: str) -> tuple:
        """处理中文路径：如有非ASCII字符则复制到项目临时目录"""
        if not path:
            return path, False
        try:
            path.encode('ascii')
            return path, False
        except UnicodeEncodeError:
            ext = os.path.splitext(path)[1] or '.mp3'
            tmp_name = f"mp3st_media_{os.urandom(4).hex()}{ext}"
            tmp_path = os.path.join(tmpdir, tmp_name)
            shutil.copy2(path, tmp_path)
            return tmp_path, True

    def _generate_task(self, mp3, cover, lrc, title, artist, lyricist, composer, theme, output, n_workers):
        # 在当前目录创建统一临时目录，所有临时文件集中存放
        project_tmpdir = tempfile.mkdtemp(prefix="mp3st_tmp_", dir=".")
        self._log(f"临时目录: {project_tmpdir}")
        try:
            self._log(f"开始生成: {title}")
            self._log(f"主题: {THEME_LABELS.get(theme, theme)}")
            self._log(f"并行核心数: {n_workers}")

            # 处理中文路径（复制到项目临时目录）
            mp3_resolved, mp3_is_tmp = self._resolve_media_path(mp3, project_tmpdir)
            cover_resolved, cover_is_tmp = self._resolve_media_path(cover, project_tmpdir)
            lrc_resolved, lrc_is_tmp = self._resolve_media_path(lrc, project_tmpdir) if lrc else (None, False)

            # 自动下载歌词（必须在创建 VideoGenerator 之前完成）
            if not lrc_resolved:
                self._log("正在搜索歌词...")
                lyrics = LyricsDownloader.download(title, artist)
                if lyrics:
                    lrc_resolved = os.path.join(project_tmpdir, "auto_downloaded.lrc")
                    with open(lrc_resolved, "w", encoding="utf-8") as f:
                        f.write(lyrics)
                    self._log("歌词已自动下载")
                else:
                    self._log("未找到歌词，将生成无歌词视频")

            # 创建生成器（使用解析后的路径，包含已下载的歌词）
            generator = VideoGenerator(
                mp3_path=mp3_resolved,
                cover_path=cover_resolved,
                lrc_path=lrc_resolved,
                title=title,
                artist=artist,
                lyricist=lyricist,
                composer=composer,
                theme_name=theme,
                output_path=output,
            )

            # 歌词加载状态日志
            lyric_count = len(generator.lyric_lines)
            self._log(f"歌词行数: {lyric_count}")
            if lyric_count == 0:
                self._log("[警告] 歌词为空，视频将不显示歌词")

            n_frames = int(generator.duration * generator.fps)
            self._log(f"总帧数: {n_frames}, 时长: {generator.duration:.1f}s")
            self._log(f"MP3 路径: {mp3_resolved}")
            self._log(f"封面路径: {cover_resolved}")
            self._log(f"输出路径: {output}")

            import time as _tm
            gen_start = _tm.time()

            def progress_callback(current, total):
                progress = current / total * 100
                self.root.after(0, lambda p=progress: self._update_progress(p))
                if current % 30 == 0 or current == total:
                    elapsed = _tm.time() - gen_start
                    eta = elapsed / current * (total - current) if current > 0 else 0
                    self.root.after(0, lambda c=current, t=total, e=elapsed, a=eta: self._log(f"渲染进度: {c}/{t}  已用:{e:.1f}s  预计剩余:{a:.1f}s"))

            result = generator.generate(
                progress_callback=progress_callback,
                n_workers=n_workers,
                tmpdir=project_tmpdir,
                stop_event=self.stop_event,
            )
            if self.stop_event.is_set():
                self._log("⏹ 生成已被用户停止")
                return
            total_elapsed = _tm.time() - gen_start
            total_min = total_elapsed / 60.0
            self.root.after(0, lambda tm=total_min: self._log(f"总耗时: {tm:.2f} 分钟"))

            self.root.after(0, lambda r=result, tm=total_min: self._on_success(r, tm))

        except Exception as e:
            if self.stop_event.is_set():
                self.root.after(0, lambda: self._on_stopped())
            else:
                import traceback
                tb = traceback.format_exc()
                self.root.after(0, lambda err=str(e), trace=tb: self._on_error(err, trace))
        finally:
            # 清除项目临时目录（包含所有临时文件：音频副本、封面副本、帧图片、LRC）
            if os.path.exists(project_tmpdir):
                import shutil
                shutil.rmtree(project_tmpdir, ignore_errors=True)
                self._log(f"[清理] 已删除临时目录: {project_tmpdir}")
            self.root.after(0, lambda: self.btn_stop.configure(state=tk.DISABLED))

    def _update_progress(self, value: float):
        self.progress["value"] = value

    def _on_success(self, path: str, total_min: float = 0):
        self.is_generating = False
        self.btn_generate.configure(state=tk.NORMAL, text="🎬 生成视频")
        self.progress["value"] = 100
        self._log(f"✅ 生成成功: {path}")
        msg = f"视频已生成:\n{path}"
        if total_min > 0:
            msg += f"\n\n总耗时: {total_min:.2f} 分钟"
        messagebox.showinfo("完成", msg)

    def _on_stopped(self):
        self.is_generating = False
        self.btn_generate.configure(state=tk.NORMAL, text="🎬 生成视频")
        self._log("⏹ 生成已停止")
        messagebox.showinfo("已停止", "视频生成已停止，未输出文件")

    def _on_error(self, error: str, trace: str = ""):
        self.is_generating = False
        self.btn_generate.configure(state=tk.NORMAL, text="🎬 生成视频")
        self._log(f"❌ 错误: {error}")
        if trace:
            for line in trace.split("\n"):
                if line.strip():
                    self._log(f"   {line}")
        messagebox.showerror("生成失败", error)


def main():
    root = tk.Tk()
    app = MP3VideoGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
