# Reconstructed build configuration, not the missing original V1.0.0 spec.
from pathlib import Path
import os

root = Path(SPECPATH)
runtime = root / 'recovered_runtime'
datas = []
for path in runtime.rglob('*'):
    if path.is_file() and '__pycache__' not in path.parts and path.suffix in {'.py', '.pyc', '.json'}:
        datas.append((str(path), str(Path('recovered_runtime') / path.parent.relative_to(runtime))))
        if path.is_relative_to(runtime / 'examples'):
            datas.append((str(path), str(path.parent.relative_to(runtime))))

analysis = Analysis([str(root / 'recovery_launcher.py')], pathex=[str(root)], binaries=[], datas=datas,
                    hiddenimports=['PySide6.QtCore', 'PySide6.QtGui', 'PySide6.QtWidgets',
                                   'numpy', 'sqlite3', 'csv', 'hashlib', 'json', 'random'],
                    hookspath=[], hooksconfig={}, runtime_hooks=[], excludes=[], noarchive=False)
# Qt uses Windows' ICU interface (unversioned exports). A locally installed
# ICU DLL may be discovered through PATH but provide only versioned exports;
# bundling it shadows the Windows library and makes QtCore fail to load.
analysis.binaries = [entry for entry in analysis.binaries
                     if Path(entry[0]).name.lower() not in {'icuuc.dll', 'icudt78.dll'}]
pyz = PYZ(analysis.pure)
exe = EXE(pyz, analysis.scripts, [], exclude_binaries=True, name='UAVNavigationSimulator_RECOVERY',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=os.environ.get('UAV_RECOVERY_CONSOLE') == '1')
coll = COLLECT(exe, analysis.binaries, analysis.datas, strip=False, upx=False,
               name='UAVNavigationSimulator_RECOVERY')
