@echo off
title 打包全部版本

echo ========================================
echo   MP3 歌词视频生成器 - 全部打包脚本
echo ========================================
echo.

:: 检查 Python
python --version >/dev/null 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请确保已安装并添加到 PATH
    pause
    exit /b 1
)

:: 检查 PyInstaller
pyinstaller --version >/dev/null 2>&1
if errorlevel 1 (
    echo [提示] 正在安装 PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo [错误] PyInstaller 安装失败
        pause
        exit /b 1
    )
)

echo [1/6] 清理旧构建...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo [2/6] 打包 GUI 版本...
pyinstaller --noconfirm --onefile --windowed ^
  --name "mp3-subtitle-tool" ^
  --add-data "assets;assets" ^
  --add-data "core;core" ^
  --add-data "themes;themes" ^
  --add-data "config.py;." ^
  --add-data "docs;docs" ^
  --hidden-import "core.lrc_parser" ^
  --hidden-import "core.lyrics_downloader" ^
  --hidden-import "core.audio_analyzer" ^
  --hidden-import "core.theme_engine" ^
  --hidden-import "core.info_renderer" ^
  --hidden-import "core.vinyl_renderer" ^
  --hidden-import "core.lyrics_renderer" ^
  --hidden-import "core.spectrum_renderer" ^
  --hidden-import "core.video_generator" ^
  --hidden-import "themes.retro_wood" ^
  --hidden-import "themes.cyberpunk" ^
  --hidden-import "themes.minimal_white" ^
  --hidden-import "themes.vinyl_jazz" ^
  --hidden-import "themes.tape_deck" ^
  gui.py

if errorlevel 1 (
    echo [错误] GUI 打包失败！
    pause
    exit /b 1
)

echo [3/6] 打包 CLI 版本...
pyinstaller --noconfirm --onefile --console ^
  --name "mp3-subtitle-tool-cli" ^
  --add-data "assets;assets" ^
  --add-data "core;core" ^
  --add-data "themes;themes" ^
  --add-data "config.py;." ^
  --add-data "docs;docs" ^
  --hidden-import "core.lrc_parser" ^
  --hidden-import "core.lyrics_downloader" ^
  --hidden-import "core.audio_analyzer" ^
  --hidden-import "core.theme_engine" ^
  --hidden-import "core.info_renderer" ^
  --hidden-import "core.vinyl_renderer" ^
  --hidden-import "core.lyrics_renderer" ^
  --hidden-import "core.spectrum_renderer" ^
  --hidden-import "core.video_generator" ^
  --hidden-import "themes.retro_wood" ^
  --hidden-import "themes.cyberpunk" ^
  --hidden-import "themes.minimal_white" ^
  --hidden-import "themes.vinyl_jazz" ^
  --hidden-import "themes.tape_deck" ^
  main.py

if errorlevel 1 (
    echo [错误] CLI 打包失败！
    pause
    exit /b 1
)

echo [4/6] 复制额外文件到 dist...
if not exist "dist ssets" mkdir "dist ssets"
xcopy /s /y /i "assets\*" "dist ssets" >/dev/null 2>&1
if exist "README.md" copy /y "README.md" "dist" >/dev/null 2>&1

echo.
echo ========================================
echo   全部打包完成！
echo ========================================
echo 输出文件:
echo   dist\mp3-subtitle-tool.exe
echo   dist\mp3-subtitle-tool-cli.exe
echo.
pause
