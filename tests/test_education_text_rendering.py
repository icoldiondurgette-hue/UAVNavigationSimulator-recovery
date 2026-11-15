"""Mathematical comparisons in lesson content must remain visible."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME=Path(__file__).resolve().parents[1]/'recovered_runtime'


def test_less_than_signs_are_rendered_as_text(tmp_path):
    env=os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME),APPDATA=str(tmp_path),LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8',QT_QPA_PLATFORM='offscreen')
    code='''
from PySide6.QtWidgets import QApplication,QLabel
from PySide6.QtGui import QTextDocument
from ui.education_page import EducationPage
app=QApplication([]);page=EducationPage()
def rendered(marker):
    matches=[x for x in page.card_container.findChildren(QLabel) if marker in x.text()]
    assert matches,marker
    doc=QTextDocument();doc.setHtml(matches[0].text());return doc.toPlainText()
assert '如果 θ < 0，则加 360°' in rendered('1.2 航向角计算公式')
text=rendered('1.4 计算过程演示')
assert 'ΔE>0, ΔN<0 → 第二象限' in text
assert 'ΔE<0, ΔN<0 → 第三象限' in text
assert 'Step 6：输出航向角' in text
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode==0,result.stdout+result.stderr
