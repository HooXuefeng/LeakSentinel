# -*- mode: python ; coding: utf-8 -*-

import os


a = Analysis(
    ['snowlens_qt.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('assets/snowlens-icon.ico', 'assets'),
        ('assets/snowlens-icon.png', 'assets'),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

# Qt uses Windows' system ICU. Some Python installations also expose an
# unrelated ICU 78 build, which PyInstaller may collect and place ahead of
# System32. That produces "DLL load failed ... procedure not found" while
# importing QtCore. Keep the packaged app on the same ICU path as a normal
# PySide6 launch and leave Universal CRT resolution to supported Windows.
blocked_runtime_names = {"icuuc.dll", "icudt78.dll", "ucrtbase.dll"}
a.binaries = [
    entry for entry in a.binaries
    if os.path.basename(entry[0]).lower() not in blocked_runtime_names
    and not os.path.basename(entry[0]).lower().startswith("api-ms-win-")
]
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='SnowLens',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/snowlens-icon.ico'],
)
