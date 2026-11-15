"""Recovery builds must be isolated from original releases and user data."""
from pathlib import Path
import os
import subprocess
import sys
import time
import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_recovery_build_config_is_present():
    assert (ROOT / 'build_recovery.spec').is_file()
    assert (ROOT / 'recovery_launcher.py').is_file()


def test_recovery_launcher_compiles():
    source = ROOT / 'recovery_launcher.py'
    compile(source.read_text(encoding='utf-8'), str(source), 'exec')


def test_recovery_build_filters_incompatible_icu_libraries():
    spec = (ROOT / 'build_recovery.spec').read_text(encoding='utf-8')
    assert "'icuuc.dll'" in spec and "'icudt78.dll'" in spec


def test_packaged_recovery_starts_in_isolated_user_directory(tmp_path):
    exe = os.environ.get('UAV_RECOVERY_EXE')
    if not exe:
        pytest.skip('Set UAV_RECOVERY_EXE to a freshly built recovery executable')
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    # Frozen get_resource() resolves against _MEIPASS, not recovered_runtime.
    bundled = Path(exe).parent / '_internal' / 'examples'
    examples = list((ROOT / 'recovered_runtime' / 'examples').glob('*.json'))
    assert examples, 'No recovery examples available to verify'
    for example in examples:
        assert (bundled / example.name).read_bytes() == example.read_bytes()
    process = subprocess.Popen([exe], env=env, cwd=str(Path(exe).parent),
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log = tmp_path / 'UAVNavigationSimulator' / 'logs' / 'uav_simulator.log'
    try:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline and process.poll() is None:
            if log.exists() and 'Application started' in log.read_text(encoding='utf-8'):
                break
            time.sleep(0.1)
        assert process.poll() is None, f'process exited with {process.returncode}'
        assert log.exists() and 'Application started' in log.read_text(encoding='utf-8')
        assert not (tmp_path / 'UAVNavigationSimulator' / 'logs' / 'startup_error.log').exists()
    finally:
        if process.poll() is None:
            process.terminate()
        process.wait(timeout=10)


def test_packaged_recovery_does_not_need_python_environment(tmp_path):
    exe = os.environ.get('UAV_RECOVERY_EXE')
    if not exe:
        pytest.skip('Set UAV_RECOVERY_EXE to a freshly built recovery executable')
    if os.name != 'nt':
        pytest.skip('The recovery executable is a Windows build')
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(('PYTHON', 'QT_'))}
    env.update(APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PATH=str(Path(os.environ['SYSTEMROOT']) / 'System32'), QT_QPA_PLATFORM='offscreen')
    process = subprocess.Popen([exe], env=env, cwd=str(Path(exe).parent),
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log = tmp_path / 'UAVNavigationSimulator' / 'logs' / 'uav_simulator.log'
    try:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline and process.poll() is None:
            if log.exists() and 'Application started' in log.read_text(encoding='utf-8'):
                break
            time.sleep(0.1)
        assert process.poll() is None, f'process exited with {process.returncode}'
        assert log.exists() and 'Application started' in log.read_text(encoding='utf-8')
        assert not (log.parent / 'startup_error.log').exists()
    finally:
        if process.poll() is None:
            process.terminate()
        process.wait(timeout=10)
