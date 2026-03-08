# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['c:\\Users\\Administrator\\Desktop\\Excel Instrument 2.7.10.3 (2) (2)\\Excel Instrument\\server_launcher.py'],
    pathex=[],
    binaries=[],
    datas=[('c:\\Users\\Administrator\\Desktop\\Excel Instrument 2.7.10.3 (2) (2)\\Excel Instrument\\index.html', '.'), ('c:\\Users\\Administrator\\Desktop\\Excel Instrument 2.7.10.3 (2) (2)\\Excel Instrument\\tutorial.html', '.'), ('c:\\Users\\Administrator\\Desktop\\Excel Instrument 2.7.10.3 (2) (2)\\Excel Instrument\\function_pages', 'function_pages'), ('c:\\Users\\Administrator\\Desktop\\Excel Instrument 2.7.10.3 (2) (2)\\Excel Instrument\\functions', 'functions'), ('c:\\Users\\Administrator\\Desktop\\Excel Instrument 2.7.10.3 (2) (2)\\Excel Instrument\\src', 'src'), ('c:\\Users\\Administrator\\Desktop\\Excel Instrument 2.7.10.3 (2) (2)\\Excel Instrument\\.env', '.'), ('c:\\Users\\Administrator\\Desktop\\Excel Instrument 2.7.10.3 (2) (2)\\Excel Instrument\\config.py', '.'), ('c:\\Users\\Administrator\\Desktop\\Excel Instrument 2.7.10.3 (2) (2)\\Excel Instrument\\instance', 'instance')],
    hiddenimports=['flask', 'flask_cors', 'pandas', 'openpyxl', 'openpyxl.drawing.image', 'openpyxl.utils', 'docx', 'PIL', 'PIL.Image', 'PIL.ImageDraw', 'PIL.ImageFont', 'werkzeug.serving', 'bcrypt', 'flask_jwt_extended', 'flask_sqlalchemy', 'redis', 'celery', 'flask_caching', 'prometheus_client', 'prometheus_flask_exporter', 'sentry_sdk', 'auth.models', 'auth.routes', 'auth.utils', 'services', 'services.watermark_service', 'monitoring', 'config'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'unittest', 'test', 'tests', 'pydoc'],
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
    name='Excel_Instrument',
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
)
