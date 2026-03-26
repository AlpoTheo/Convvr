# -*- mode: python ; coding: utf-8 -*-
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

datas = []
datas += collect_data_files('customtkinter')
datas += collect_data_files('nbconvert')
datas += collect_data_files('xhtml2pdf')
datas += collect_data_files('reportlab')

hiddenimports = collect_submodules('nbconvert') + collect_submodules('nbformat')
hiddenimports += collect_submodules('xhtml2pdf')
hiddenimports += collect_submodules('reportlab')
hiddenimports += collect_submodules('html5lib')
hiddenimports += [
    'customtkinter',
    'PIL',
    'jupyter_client',
    'jupyter_client.provisioning',
    'jupyter_client.provisioning.local_provisioner',
    'arabic_reshaper',
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinterweb', 'weasyprint', 'latex_check'],
    noarchive=False,
)

pyz = PYZ(a.pure)

icon_path = 'app/assets/icon.ico' if os.path.exists('app/assets/icon.ico') else None

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Convrr',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    icon=icon_path,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Convrr',
)
