"""
应用资源路径、用户配置和运行日志。






"""
 
import os, sys, json, logging
from pathlib import Path
 
 
# ---- 资源路径 ----
 
def get_app_dir() -> Path:
    """应用根目录（开发/打包兼容）"""
    if getattr(sys, 'frozen', False):
        return Path(sys._MEIPASS)
    return Path(__file__).parent.parent
 
 
def get_user_data_dir() -> Path:
    """用户可写数据目录"""
    appdata = os.environ.get("APPDATA", os.path.expanduser("~"))
    d = Path(appdata) / "UAVNavigationSimulator"
    d.mkdir(parents=True, exist_ok=True)
    return d
 
 
def get_resource(path: str) -> Path:
    """获取资源文件路径（只读）"""
    return get_app_dir() / path
 
 
def get_user_file(path: str) -> Path:
    """获取用户数据文件路径（可写）"""
    return get_user_data_dir() / path
 
 
# ---- 配置管理 ----
 
DEFAULT_CONFIG = {
    "version": "1.0.0",
    "airspeed": 10.0,
    "distance_unit": "m",
    "speed_unit": "m/s",
    "recent_tasks": [],
    "window_width": 1400,
    "window_height": 900,
}
 
 
def load_config() -> dict:
    """加载配置文件"""
    path = get_user_file("config.json")
    try:
        if path.exists():
            cfg = json.loads(path.read_text(encoding="utf-8"))
            # 合并默认值（兼容新字段）
            merged = {**DEFAULT_CONFIG, **cfg}
            return merged
    except Exception:
        import traceback, sys
        print(f"[WARN] Config load failed, using defaults: {traceback.format_exc()}", file=sys.stderr)
    return dict(DEFAULT_CONFIG)
 
 
def save_config(cfg: dict):
    """保存配置文件"""
    path = get_user_file("config.json")
    path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
 
 
# ---- 日志系统 ----
 
_logger = None
 
 
def get_logger() -> logging.Logger:
    global _logger
    if _logger is not None:
        return _logger
 
    log_dir = get_user_data_dir() / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
 
    _logger = logging.getLogger("UAVSim")
    _logger.setLevel(logging.INFO)
 
    if not _logger.handlers:
        fh = logging.FileHandler(log_dir / "uav_simulator.log", encoding="utf-8")
        fh.setLevel(logging.INFO)
        fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        _logger.addHandler(fh)
 
    return _logger
 
 
def log_info(msg: str):
    get_logger().info(msg)
 
 
def log_error(msg: str, exc_info=False):
    get_logger().error(msg, exc_info=exc_info)
