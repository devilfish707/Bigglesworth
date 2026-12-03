# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec file for the macOS app bundle; run macos/build_app.sh to use it.

import os

root = os.path.abspath(os.path.join(SPECPATH, '..'))
package = os.path.join(root, 'bigglesworth')
editorWidgets = os.path.join(package, 'editorWidgets')

version = {}
with open(os.path.join(package, 'version.py')) as versionFile:
    exec(versionFile.read(), version)
versionStr = version['__version__']

# all modules of the package (some of them are only imported by the .ui files)
hiddenimports = []
for dirPath, dirNames, fileNames in os.walk(package):
    dirNames[:] = [d for d in dirNames if d != '__pycache__']
    for fileName in fileNames:
        if not fileName.endswith('.py'):
            continue
        modPath = os.path.relpath(os.path.join(dirPath, fileName), root)[:-3].replace(os.sep, '.')
        if modPath.endswith('.__init__'):
            modPath = modPath[:-len('.__init__')]
        hiddenimports.append(modPath)

# custom widgets are imported as top level modules, as the .ui files expect
hiddenimports += [f[:-3] for f in os.listdir(editorWidgets) if f.endswith('.py')]

hiddenimports += [
    'PyQt5.QtSql', 'PyQt5.QtHelp', 'PyQt5.QtMultimedia', 'PyQt5.QtPrintSupport', 'PyQt5.QtSvg',
    'PyQt5.QtNetwork', 'PyQt5.uic', 'rtmidi', 'soundfile', 'unidecode',
    ]

datas = [
    (os.path.join(package, 'ui'), 'bigglesworth/ui'),
    (os.path.join(package, 'presets'), 'bigglesworth/presets'),
    (os.path.join(package, 'firmware'), 'bigglesworth/firmware'),
    (os.path.join(package, 'help.qhc'), 'bigglesworth'),
    (os.path.join(package, 'help.qch'), 'bigglesworth'),
    (os.path.join(editorWidgets, 'pianokbmap.json'), 'bigglesworth/editorWidgets'),
    (os.path.join(editorWidgets, 'pianokbmap.json'), '.'),
    ]

a = Analysis(
    [os.path.join(root, 'Bigglesworth.py')],
    pathex=[root, editorWidgets],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=['PyQt4', 'PySide', 'PySide2', 'PySide6', 'PyQt6', 'pyalsa', 'mididings', 'tkinter'],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Bigglesworth',
    debug=False,
    strip=False,
    upx=False,
    console=False,
    argv_emulation=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name='Bigglesworth',
)

app = BUNDLE(
    coll,
    name='Bigglesworth.app',
    icon=os.path.join(root, 'resources', 'bigglesworth_icon.icns'),
    bundle_identifier='it.jidesk.bigglesworth',
    version=versionStr,
    info_plist={
        'CFBundleName': 'Bigglesworth',
        'CFBundleDisplayName': 'Bigglesworth',
        'CFBundleShortVersionString': versionStr,
        'CFBundleVersion': versionStr,
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '11.0',
    },
)
