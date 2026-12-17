# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    datas=[('templates', 'templates'), ('static', 'static')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

# 3.1 (docs/build.md): a folder, not one file. A one-file exe unpacked
# Python, every template and every picture into a temporary folder at each
# start, and Windows scanned all of it again; the folder is unpacked once,
# by unzipping. No console: the app opens in a window of its own and writes
# what it prints to ifma.log. No UPX: a packed exe starts slower and alarms
# virus scanners.
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='IFMA',
    icon='static/fw/icon.ico',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='IFMA',
)
