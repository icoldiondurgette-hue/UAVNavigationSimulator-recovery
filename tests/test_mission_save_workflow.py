"""Saving an existing mission should not prompt for another destination."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME=Path(__file__).resolve().parents[1]/'recovered_runtime'


def test_save_existing_file_does_not_show_save_as(tmp_path):
    env=os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME),APPDATA=str(tmp_path),LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8',QT_QPA_PLATFORM='offscreen',MISSION_TARGET=str(tmp_path/'mission.json'))
    code='''
import json,os
from PySide6.QtWidgets import QApplication,QFileDialog
from ui.main_window import MainWindow
app=QApplication([]);calls=[]
QFileDialog.getSaveFileName=lambda *a,**kw: (calls.append('save_as') or ('',''))
w=MainWindow()
w._on_waypoint_add_requested(0,0);w._on_waypoint_add_requested(100,40)
w._current_file=os.environ['MISSION_TARGET']
w._on_save_mission()
assert calls==[],calls
with open(w._current_file,encoding='utf-8') as f:data=json.load(f)
assert len(data['waypoints'])==2 and data['waypoints'][1]['east']==100
w.close()
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode==0,result.stdout+result.stderr
