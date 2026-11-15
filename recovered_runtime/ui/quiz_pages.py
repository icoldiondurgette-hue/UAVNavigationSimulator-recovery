"""Hybrid quiz page: recovered learning pages plus original practice bytecode.

This bridge is temporary until PracticePage can be reconstructed in full.
"""
import importlib.machinery
import importlib.util
from pathlib import Path
import sys

_name = 'ui._release_quiz_pages'
_loader = importlib.machinery.SourcelessFileLoader(_name, str(Path(__file__).with_suffix('.pyc')))
_spec = importlib.util.spec_from_loader(_name, _loader)
_release = importlib.util.module_from_spec(_spec)
sys.modules[_name] = _release
_loader.exec_module(_release)

# Preserve the release module's public API while replacing recovered classes.
for _key, _value in vars(_release).items():
    if not _key.startswith('_'):
        globals()[_key] = _value

from .learning_pages import ExamPage, WrongBookPage, LearningRecordsPage
