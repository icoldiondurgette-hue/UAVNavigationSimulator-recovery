"""
无人机地面站航向与航迹教学仿真系统 V1.0.0
UAV Heading and Trajectory Teaching Simulation System
 
主入口文件 —— 启动 GUI 桌面应用
"""
 
import sys
import os
import traceback
from datetime import datetime
from pathlib import Path
 
# 确保项目根目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
 
 
def _write_startup_error(exc_info):
    """写入启动错误日志（即使 GUI 完全无法启动也能工作）"""
    try:
        import os as _os
        appdata = _os.environ.get("APPDATA", _os.path.expanduser("~"))
        log_dir = Path(appdata) / "UAVNavigationSimulator" / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_path = log_dir / "startup_error.log"
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"\n{'='*60}\n")
            f.write(f"Time: {datetime.now().isoformat()}\n")
            f.write(f"Args: {sys.argv}\n")
            f.write(f"CWD: {os.getcwd()}\n")
            f.write(f"Executable: {sys.executable}\n")
            f.write(f"Frozen: {getattr(sys, 'frozen', False)}\n")
            f.write(f"MEIPASS: {getattr(sys, '_MEIPASS', 'N/A')}\n")
            f.write(f"PATH: {sys.path}\n")
            traceback.print_exception(*exc_info, file=f)
        return str(log_path)
    except Exception:
        # Last resort: stderr
        traceback.print_exception(*exc_info)
        return None
 
 
def main():
    """程序主入口 —— 启动 PySide6 GUI 应用"""
    try:
        from PySide6.QtWidgets import QApplication
 
        app = QApplication(sys.argv)
        app.setApplicationName("UAVNavigationSimulator")
 
        # 延迟导入主窗口
        from ui.main_window import MainWindow
        window = MainWindow()
        window.show()
 
        sys.exit(app.exec())
 
    except Exception:
        log_path = _write_startup_error(sys.exc_info())
        # 尝试弹出错误提示
        try:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(
                None, "启动失败",
                f"软件启动时发生错误。\n\n"
                f"错误日志：{log_path or '无法写入日志'}\n\n"
                f"请将此日志发送给开发者。"
            )
        except Exception:
            pass
        sys.exit(1)
 
 
if __name__ == "__main__":
    main()
