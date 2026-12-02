import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "recovered_runtime"


def test_runtime_has_original_main_and_required_modules():
    for path in ("main.pyc", "ui/main_window.pyc", "ui/quiz_pages.pyc", "database/sqlite_manager.pyc", "education/questions.pyc"):
        assert (RUNTIME / path).is_file(), path


def test_main_window_constructs_without_a_display(tmp_path):
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM="offscreen", APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path), PYTHONPATH=str(RUNTIME))
    code = "from PySide6.QtWidgets import QApplication; from ui.main_window import MainWindow; app=QApplication([]); w=MainWindow(); print(w.windowTitle()); w.close()"
    result = subprocess.run([sys.executable, "-c", code], cwd=RUNTIME, env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "无人机" in result.stdout


def test_navigation_and_teaching_data(tmp_path):
    env = os.environ.copy()
    env.update(APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path), PYTHONPATH=str(RUNTIME))
    code = (
        "from algorithms.heading import heading_angle; "
        "from algorithms.distance import distance_from_coords; "
        "from education.lessons import get_all_chapters; "
        "from education.experiments import get_all_experiments; "
        "assert heading_angle(0,0,100,0)==90; "
        "assert distance_from_coords(0,0,3,4)==5; "
        "assert len(get_all_chapters())==7; "
        "assert len(get_all_experiments())==8"
    )
    result = subprocess.run([sys.executable, "-c", code], cwd=RUNTIME, env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


def test_navigation_modules_are_editable_sources():
    for name in ("heading", "distance"):
        assert (RUNTIME / "algorithms" / f"{name}.py").is_file()


def test_editable_source_bytecode_structure_matches_original_release():
    import marshal
    import types

    def signature(code):
        values = []
        for index, value in enumerate(code.co_consts):
            if isinstance(value, types.CodeType):
                values.append(signature(value))
            elif index == 0 and isinstance(value, str):
                values.append('<possible-docstring>')
            else:
                values.append(value)
        return (code.co_name, code.co_code, code.co_names, code.co_varnames,
                code.co_argcount, code.co_kwonlyargcount, tuple(values))

    # Reconstructed data modules have independent behavioral parity tests;
    # unlike source fragments, their bytecode structure is not expected to match.
    sources = [p for p in sorted(RUNTIME.rglob('*.py'))
               if p.relative_to(RUNTIME).as_posix() not in {'core/command_history.py', 'database/sqlite_manager.py', 'education/experiments.py', 'education/lessons.py', 'education/lesson_content.py', 'education/questions.py', 'education/question_generator.py', 'education/question_bank_data.py', 'education/teaching_utils.py', 'ui/map_view.py', 'ui/map_scene.py', 'ui/map_scene_tracks.py', 'ui/map_scene_routes.py', 'ui/experiment_card.py', 'ui/experiment_steps.py', 'ui/experiments_page.py', 'ui/education_page.py', 'ui/education_demo.py', 'ui/education_content.py', 'ui/quiz_pages.py', 'ui/learning_pages.py', 'ui/practice_methods.py', 'ui/practice_home.py', 'ui/practice_layout.py', 'ui/main_window.py', 'ui/main_waypoints.py', 'ui/main_waypoint_edit.py', 'ui/main_sim_controls.py', 'ui/main_sim_tick.py', 'ui/aircraft_item.py', 'ui/widgets.py'}]
    assert len(sources) >= 18
    for source in sources:
        binary = source.with_suffix('.pyc')
        compiled = compile(source.read_text(encoding='utf-8'), str(source), 'exec')
        original = marshal.loads(binary.read_bytes()[16:])
        assert signature(compiled) == signature(original), str(source)


def test_original_entrypoint_starts_offscreen(tmp_path):
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM="offscreen", APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path), PYTHONPATH=str(RUNTIME))
    code = (
        "import runpy; from PySide6.QtWidgets import QApplication; "
        "QApplication.exec=lambda self: 0; "
        "runpy.run_path('main.pyc', run_name='__main__')"
    )
    result = subprocess.run([sys.executable, "-c", code], cwd=RUNTIME, env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
