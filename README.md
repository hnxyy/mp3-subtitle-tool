# 🎵 MP3 歌词视频生成器

将 MP3 音频、LRC 歌词和封面图片合成为精美的 MP4 视频。支持旋转黑胶唱片动画、同步滚动歌词、实时频谱可视化，以及 5 种精美主题切换。

---

## ✨ 功能特性

- 🎬 **视频合成** — 将 MP3 + 封面 + 歌词 合成为 1920×1080 的 MP4 视频
- 🎵 **旋转黑胶唱片** — 真实沟槽纹理、封面标签、唱针臂，持续匀速旋转动画
- 📜 **同步滚动歌词** — LRC 时间戳精确同步，当前行主题色高亮，平滑滚动过渡
- 📊 **频谱 VU 表** — 72 频段实时频谱可视化，柱状图带圆角和渐变色彩
- 🎨 **5 种精美主题** — 复古木纹、赛博朋克、极简白、黑胶爵士、磁带机
- 🔍 **歌词自动下载** — 支持网易云音乐、酷狗音乐搜索，自动回退
- 🚀 **多进程并行渲染** — 自动利用多核 CPU，渲染速度提升 10-15 倍
- ⏹ **可随时停止生成** — GUI 界面提供停止按钮，立即中断渲染
- 🗂️ **临时目录统一管理** — 所有临时文件集中到项目目录，生成后自动清除
- 🎛️ **高度可配置** — 分辨率、帧率、主题、进程数、输出路径均可自定义

---

## 🖼️ 主题预览

### 复古木纹（默认）

![复古木纹](assets/preview_retro_wood.jpg)

深棕色木纹纹理背景，橙红色歌词高亮，暖色调频谱，最接近经典播放器风格。

---

### 赛博朋克

![赛博朋克](assets/preview_cyberpunk.jpg)

深蓝紫网格背景，霓虹青色/粉色文字，科技感十足的视觉体验。

---

### 极简白

![极简白](assets/preview_minimal_white.jpg)

纯白背景，大量留白，黑灰配色，简约优雅的现代风格。

---

### 黑胶爵士

![黑胶爵士](assets/preview_vinyl_jazz.jpg)

聚光灯效果，暖金色文字，营造爵士俱乐部的沉浸氛围。

---

### 磁带机

![磁带机](assets/preview_tape_deck.jpg)

米色磁带机面板，螺丝装饰，复古绿色 LED 频谱，怀旧气息浓厚。

---

## 📦 安装依赖

### 系统要求

- Python 3.8+
- FFmpeg（[下载地址](https://ffmpeg.org/download.html)，需添加到系统 PATH）

### Python 依赖

```bash
pip install -r requirements.txt
```

主要依赖：

| 包 | 用途 |
|---|---|
| `Pillow` | 图像逐帧渲染 |
| `librosa` | 音频频谱分析（STFT） |
| `numpy` | 数值计算与频谱数据处理 |
| `requests` | 歌词自动下载 |

### 配置镜像源

```bash
# 阿里云（推荐）
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com

# 清华大学
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/ --trusted-host pypi.tuna.tsinghua.edu.cn
```

---

## 🚀 快速开始

本项目提供 **GUI 图形界面** 和 **命令行** 两种使用方式。

### 🖥️ GUI 界面（推荐）

```bash
python gui.py
```

界面功能：
- 可视化文件选择（MP3、封面、LRC）
- 歌曲信息输入（歌名、作者、词曲）
- 主题下拉选择（中文显示）
- **并行核心数设置**：可自定义渲染进程数，默认 `CPU核心数-1`
- **停止生成按钮**：生成过程中可随时中断
- 实时进度条、已用时间、预计剩余时间
- 日志区域带滚动条，实时输出渲染进度
- 总耗时以分钟为单位输出

### ⌨️ 命令行

```bash
python main.py \
  --mp3 "song.mp3" \
  --cover "cover.jpg" \
  --title "歌名" \
  --artist "作者"
```

完整参数示例：

```bash
python main.py \
  --mp3 "song.mp3" \
  --cover "cover.jpg" \
  --lrc "lyrics.lrc" \
  --title "Reborn" \
  --artist "stormzhang" \
  --lyricist "作词人" \
  --composer "作曲人" \
  --theme retro_wood \
  --output "output.mp4" \
  --fps 30
```

---

## 📋 参数说明

| 参数 | 必填 | 默认值 | 说明 |
|---|---|---|---|
| `--mp3` | ✅ | - | MP3 音频文件路径 |
| `--cover` | ✅ | - | 封面图片路径（JPG/PNG） |
| `--lrc` | ❌ | 自动下载 | LRC 歌词文件路径 |
| `--title` | ✅ | - | 歌曲名 |
| `--artist` | ❌ | `""` | 艺术家 |
| `--lyricist` | ❌ | `""` | 作词 |
| `--composer` | ❌ | `""` | 作曲 |
| `--theme` | ❌ | `retro_wood` | 视觉主题 |
| `--output` | ❌ | `output.mp4` | 输出文件路径 |
| `--width` | ❌ | `1920` | 视频宽度 |
| `--height` | ❌ | `1080` | 视频高度 |
| `--fps` | ❌ | `30` | 视频帧率 |
| `--workers` | ❌ | `CPU-1` | 并行渲染进程数（多进程加速） |
| `--no-download` | ❌ | - | 禁止自动下载歌词 |

### 可用主题

| 主题名 | 描述 |
|---|---|
| `retro_wood` | 复古木纹（默认） |
| `cyberpunk` | 赛博朋克 |
| `minimal_white` | 极简白 |
| `vinyl_jazz` | 黑胶爵士 |
| `tape_deck` | 磁带机 |

---

## 🏗️ 项目结构

```
mp3-subtitle-tool/
├── main.py                  # CLI 入口
├── gui.py                   # GUI 图形界面（tkinter）
├── config.py                # 全局配置、默认参数、字体路径
├── requirements.txt         # Python 依赖
├── README.md                # 本文件
├── build-gui.bat            # 打包 GUI 版本批处理
├── build-cli.bat            # 打包 CLI 版本批处理
├── build-all.bat            # 一键打包全部版本
├── docs/
│   └── plan.md              # 实现计划文档
├── assets/
│   ├── fonts/               # 字体文件（建议放置中文字体）
│   ├── textures/            # 主题背景纹理资源
│   └── preview_*.jpg        # 5 种主题预览图
├── core/                    # 核心模块
│   ├── lrc_parser.py        # LRC 歌词解析（支持 UTF-8/GBK 自动检测）
│   ├── lyrics_downloader.py # 歌词自动下载（网易云/酷狗）
│   ├── audio_analyzer.py    # 音频分析（STFT 频谱/VU 表）
│   ├── theme_engine.py      # 主题引擎基类与管理器
│   ├── info_renderer.py     # 歌曲信息（歌名/作者/词曲）渲染
│   ├── vinyl_renderer.py    # 黑胶唱片动画（旋转/唱针臂/高光/沟槽）
│   ├── lyrics_renderer.py   # 歌词滚动高亮渲染
│   ├── spectrum_renderer.py # 频谱 VU 表渲染（72 频段柱状图）
│   └── video_generator.py   # 视频合成器（多进程并行渲染 + ffmpeg 合成）
└── themes/                  # 主题预设（插件化设计）
    ├── retro_wood.py        # 复古木纹
    ├── cyberpunk.py         # 赛博朋克
    ├── minimal_white.py     # 极简白
    ├── vinyl_jazz.py        # 黑胶爵士
    └── tape_deck.py         # 磁带机
```

---

## 🔧 技术实现

### 视频渲染流程

整个视频生成分为 **预处理 → 并行渲染 → 视频合成** 三个阶段：

```
┌─────────────────────────────────────────────────────────────┐
│  1. 预处理（主进程，单次执行）                                    │
│     ├── 创建统一临时目录：./mp3st_tmp_xxxxxx/                    │
│     ├── 音频分析：librosa STFT → 72 频段能量数组                   │
│     ├── 歌词解析：LRC 时间戳 → 歌词行列表                          │
│     ├── 封面加载：Pillow 读取封面图                               │
│     └── 主题初始化：加载配色/字体/背景绘制函数                      │
├─────────────────────────────────────────────────────────────┤
│  2. 并行渲染（多进程，CPU 密集型）                                │
│     ├── 将总帧数平均分配到 N 个 worker 进程                       │
│     ├── 每个 worker 独立初始化渲染器（主题/唱片/歌词/频谱）          │
│     ├── 每帧调用 Pillow 绘制：背景 → 唱片 → 信息 → 歌词 → 频谱      │
│     ├── 每帧直接保存为 PNG 到统一临时目录                          │
│     └── 用户点击停止 → 立即中断渲染并清理临时目录                   │
├─────────────────────────────────────────────────────────────┤
│  3. 视频合成（主进程，调用 ffmpeg）                               │
│     └── ffmpeg -framerate 30 -i frame_%06d.png -i audio.mp3      │
│         -c:v libx264 -c:a aac -shortest output.mp4              │
├─────────────────────────────────────────────────────────────┤
│  4. 清理（主进程）                                                │
│     └── shutil.rmtree(./mp3st_tmp_xxxxxx/) 一次性清除所有临时文件   │
└─────────────────────────────────────────────────────────────┘
```

### 单帧渲染细节

每帧（1920×1080）按以下顺序绘制：

1. **背景层** — 主题背景绘制函数：
   - 复古木纹：深棕渐变 + 噪点纹理 + 暗角
   - 赛博朋克：深蓝紫渐变 + 网格线 + 扫描线
   - 极简白：纯白到浅灰渐变
   - 黑胶爵士：深灰背景 + 聚光灯椭圆叠加
   - 磁带机：米色面板 + 螺丝孔装饰

2. **黑胶唱片层** — `vinyl_renderer.py`：
   - 方形垫板（圆角矩形）
   - 黑胶沟槽纹理（20+ 条同心圆，间隔 3px）
   - 中心标签（封面图裁圆 或 歌曲名文字）
   - 唱针臂（细长臂杆 + 椭圆唱头）
   - 标签持续旋转（1.5 转/分钟）

3. **歌曲信息层** — `info_renderer.py`：
   - 歌名：48-56px 白色/主题色
   - 艺术家：24-28px 灰色
   - 词/曲：18-20px 灰色

4. **歌词层** — `lyrics_renderer.py`：
   - 可见 6-7 行，当前高亮行位于第 2 行（偏上）
   - 高亮行：主题强调色 + 大 20-30% 字号 + 加粗
   - 其他行：统一灰色 `#888888`
   - 平滑滚动：ease-out 插值过渡

5. **频谱层** — `spectrum_renderer.py`：
   - 72 根垂直柱状条，柱宽 8px，间距 3px
   - 柱高映射对应频段 RMS 能量（低频在左，高频在右）
   - 圆角柱顶，主题渐变配色
   - 时域平滑：`current = prev × 0.3 + current × 0.7`

6. **装饰层** — `theme_engine.py`：
   - 各主题特有的装饰元素（霓虹边框、分隔线、LED 灯等）

### 多进程并行渲染

**核心设计**：利用 Python `concurrent.futures.ProcessPoolExecutor` 实现多进程并行。

```python
# 工作进程初始化（每个进程只执行一次）
def _init_worker(init_args):
    global _worker_generator, _worker_tmpdir
    ...
    _worker_generator = VideoGenerator(...)  # 独立初始化渲染器
    _worker_tmpdir = tmpdir                   # 共享临时目录

# 工作进程渲染单帧
def _render_frame_worker(i):
    frame = _worker_generator._render_frame(i / fps)
    Image.fromarray(frame).save(f"{tmpdir}/frame_{i:06d}.png")
```

**进程数策略**：
- **默认**：`n_workers = max(1, cpu_count() - 1)`，留 1 个核心给系统
- **可自定义**：GUI 界面提供 Spinbox 输入，CLI 提供 `--workers` 参数
- 18 核 CPU → 默认 17 个 worker 进程并行渲染
- 每个 worker 独立完成音频分析、主题初始化、渲染器创建

**性能提升**：

| 视频时长 | 帧数（30fps） | 单进程 | 17 进程 | 提升倍数 |
|---------|-------------|--------|---------|---------|
| 3 分钟 | 5,400 帧 | ~2-3 小时 | **~10-15 分钟** | **10-15x** |
| 5 分钟 | 9,000 帧 | ~4-5 小时 | **~15-25 分钟** | **10-15x** |

**自定义进程数示例**：

```bash
# CLI：指定只用 8 个核心
python main.py --mp3 "song.mp3" --cover "cover.jpg" --title "歌名" --workers 8

# 或单进程模式（兼容性回退）
python main.py ... --workers 1
```

**临时目录管理**：
- 所有临时文件（音频副本、封面副本、帧图片、LRC 歌词）统一存放到项目当前目录的 `mp3st_tmp_xxxxxx/` 下
- 避免系统临时目录（如 `C:\Users\xxx\AppData\Local\Temp`）空间不足或磁盘 IO 慢
- 合成完成后 `finally` 块一次性 `shutil.rmtree` 整个目录，彻底清理无残留

**停止生成机制**：
- GUI 界面提供 **停止生成** 按钮，生成过程中可用
- 单进程模式：每帧渲染前检查 `threading.Event`，立即中断
- 多进程模式：每收到一帧结果后检查，调用 `executor.shutdown(wait=False)` 终止子进程
- 中断后自动清理临时目录，不输出不完整视频

**单进程降级机制**：
- 当多进程渲染因环境限制（如 PyInstaller 打包后子进程启动失败）抛出异常时，程序会自动捕获异常并降级为单进程顺序渲染
- 已渲染的部分帧会被覆盖重新生成，确保输出视频完整性
- 降级时会打印警告日志：`[警告] 多进程渲染失败，降级为单进程: ...`

### Windows 中文路径与编码兼容

| 问题场景 | 解决方案 |
|---------|---------|
| 音频文件路径含中文 | `audio_analyzer.py` 自动复制到临时英文路径再分析 |
| MP3/Cover/LRC 路径含中文 | `gui.py` 生成前自动解析为临时路径 |
| LRC 文件为 GBK 编码 | `lrc_parser.py` 依次尝试 UTF-8/GBK/GB2312/GB18030 |
| moviepy 解码 ffmpeg GBK 输出崩溃 | 完全绕过 moviepy，改用直接 `subprocess.run(ffmpeg)` |

### 主题系统

采用**插件化设计**，新增主题只需继承 `BaseTheme`：

```python
class MyTheme(BaseTheme):
    name = "my_theme"
    
    def _define_colors(self):
        return ThemeColors(...)
    
    def draw_background(self, draw, img):
        # 自定义背景绘制
        pass
```

注册后自动生效：
```python
ThemeManager.register("my_theme", MyTheme)
```

---

## 💡 注意事项

1. **中文字体** — 如果歌词或歌曲名包含中文，建议在 `assets/fonts/` 目录放置支持中文的字体文件（如 Noto Sans CJK、思源黑体、微软雅黑），否则可能回退到系统默认字体
2. **FFmpeg** — 必须安装 FFmpeg 并添加到系统 PATH，否则无法合成视频
3. **librosa 依赖** — 音频分析优先使用 librosa（需要 soundfile），未安装时自动回退到 pydub，再回退到纯随机模拟数据
4. **歌词下载** — 自动下载依赖公开 API，可能受网络或接口变更影响，建议优先使用本地 LRC 文件
5. **停止生成** — 点击停止后会立即中断渲染并清理临时目录，不会输出不完整视频
6. **性能** — 逐帧渲染是 CPU 密集型任务，建议关闭其他大型软件以释放 CPU 资源

---

## 📄 LRC 歌词格式

支持标准 LRC 格式，兼容 UTF-8 和 GBK 编码：

```
[ti:歌曲名]
[ar:艺术家]
[00:00.00]歌词第一行
[00:05.32]歌词第二行
[00:10.15]歌词第三行
```

---

## 📦 打包成可执行文件（Windows EXE）

### 1. 安装打包工具

```bash
pip install pyinstaller
```

### 2. 确认 FFmpeg 可用

打包后的 EXE 需要依赖系统 PATH 中的 `ffmpeg`，或者将 `ffmpeg.exe` 与 EXE 放在同一目录。

```bash
copy "C:\path\to\ffmpeg.exe" .
```

### 3. 打包 GUI 版本

双击 `build-gui.bat` 即可一键打包：

```bash
build-gui.bat
```

或手动执行：

```bash
pyinstaller --noconfirm --onefile --windowed ^
  --name "MP3歌词视频生成器" ^
  --add-data "assets;assets" ^
  --add-data "core;core" ^
  --add-data "themes;themes" ^
  --add-data "config.py;." ^
  --add-data "ffmpeg.exe;." ^
  gui.py
```

### 4. 打包命令行版本

双击 `build-cli.bat`：

```bash
build-cli.bat
```

### 5. 一键打包全部

```bash
build-all.bat
```

### 6. 多进程打包注意事项

使用 PyInstaller 将多进程程序打包为 EXE 时，必须在入口文件的 `if __name__ == "__main__":` 块内第一行调用 `multiprocessing.freeze_support()`，否则子进程会重复执行主程序逻辑，导致命令行参数解析失败（`error: the following arguments are required: --mp3, --cover, --title`）并最终触发 `BrokenProcessPool` 崩溃。

本项目已在 `main.py` 中处理：

```python
if __name__ == "__main__":
    multiprocessing.freeze_support()  # 确保 PyInstaller 子进程正确引导
    main()
```

> **提示**：若使用 GUI 入口 `gui.py` 打包且同样启用了多进程渲染，也建议在同一位置添加 `multiprocessing.freeze_support()`。

### 7. 打包后文件结构

```
dist/
├── MP3歌词视频生成器.exe    # GUI 可执行文件
├── mp3-subtitle-tool.exe    # CLI 可执行文件
├── ffmpeg.exe               # 视频合成依赖
└── ...
```

### 8. 使用 Nuitka 编译（可选，更高效）

```bash
pip install nuitka
python -m nuitka --standalone --onefile --enable-plugin=tk-inter ^
  --include-package=core --include-package=themes ^
  --include-data-dir=assets=assets ^
  --windows-disable-console ^
  --output-filename="MP3歌词视频生成器.exe" ^
  gui.py
```

---

## 📝 License

MIT License
