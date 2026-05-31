# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('assets', 'assets'), ('core', 'core'), ('themes', 'themes'), ('config.py', '.'), ('docs', 'docs')],
    hiddenimports=['core.lrc_parser', 'core.lyrics_downloader', 'core.audio_analyzer', 'core.theme_engine', 'core.info_renderer', 'core.vinyl_renderer', 'core.lyrics_renderer', 'core.spectrum_renderer', 'core.video_generator', 'themes.retro_wood', 'themes.cyberpunk', 'themes.minimal_white', 'themes.vinyl_jazz', 'themes.tape_deck'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='mp3-subtitle-tool-cli',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
