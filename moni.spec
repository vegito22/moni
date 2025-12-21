# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for Moni - Personal Finance Tracker

Build commands:
  macOS:   pyinstaller moni.spec
  Linux:   pyinstaller moni.spec

Output:
  dist/moni - Single executable
"""

import os
import sys
from pathlib import Path

# Get the project root directory
project_root = Path(SPECPATH)

# Collect data files
datas = [
    # Static frontend files (Vue.js build)
    (str(project_root / 'app' / 'static' / 'dist'), 'app/static/dist'),
    # CSS files (fallback)
    (str(project_root / 'app' / 'static' / 'css'), 'app/static/css'),
    # Index HTML (fallback)
    (str(project_root / 'app' / 'static' / 'index.html'), 'app/static'),
    # Database migrations
    (str(project_root / 'migrations'), 'migrations'),
    # Alembic config
    (str(project_root / 'alembic.ini'), '.'),
]

# Filter out non-existent paths
datas = [(src, dst) for src, dst in datas if os.path.exists(src)]

# Hidden imports that PyInstaller might miss
hiddenimports = [
    # FastAPI and dependencies
    'uvicorn',
    'uvicorn.logging',
    'uvicorn.loops',
    'uvicorn.loops.auto',
    'uvicorn.protocols',
    'uvicorn.protocols.http',
    'uvicorn.protocols.http.auto',
    'uvicorn.protocols.websockets',
    'uvicorn.protocols.websockets.auto',
    'uvicorn.lifespan',
    'uvicorn.lifespan.on',
    # FastAPI
    'fastapi',
    'starlette',
    'starlette.responses',
    'starlette.routing',
    'starlette.middleware',
    'starlette.middleware.cors',
    # Pydantic
    'pydantic',
    'pydantic_settings',
    'pydantic.deprecated.decorator',
    # SQLModel/SQLAlchemy
    'sqlmodel',
    'sqlalchemy',
    'sqlalchemy.dialects.sqlite',
    # OpenAI
    'openai',
    'httpx',
    # CLI
    'click',
    'rich',
    'rich.console',
    'rich.table',
    # Other
    'alembic',
    'tomllib',
    'email_validator',
]

a = Analysis(
    [str(project_root / 'app' / 'cli.py')],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclude ML dependencies (optional, large)
        'torch',
        'scikit-learn',
        'numpy',
        # Exclude dev tools
        'pytest',
        'mypy',
        'ruff',
    ],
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
    name='moni',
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
