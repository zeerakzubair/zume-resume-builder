# -*- mode: python ; coding: utf-8 -*-
# Resume Editor PyInstaller Spec File
# Author: Zeerak Zubair <zubairzeerak@gmail.com>

block_cipher = None

a = Analysis(
    ['resume_editor.py'],
    pathex=['D:\\Resume'],
    binaries=[],
    datas=[
        ('resume.yaml', '.'),  # Include default resume template
    ],
    hiddenimports=[
        'yaml',
        'fpdf',
        'fpdf.enums',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'PIL',
        'cv2',
        'torch',
        'tensorflow',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Zume',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # Disable UPX to avoid antivirus false positives
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window (GUI app)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='version_info.txt',  # Windows version info
    icon='logo.ico',  # Application icon
)
