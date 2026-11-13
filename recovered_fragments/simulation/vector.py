"""
速度三角形辅助计算，采用 E/N 平面坐标。






"""
 
import math
from PySide6.QtCore import QPointF
from PySide6.QtGui import QColor
from core.transform import en_to_scene
 
# 矢量颜色
COLOR_AIRSPEED = QColor(255, 255, 255)    # 白色 — 空速
COLOR_WIND = QColor(100, 200, 255)         # 青色 — 风速
COLOR_GROUND = QColor(255, 220, 60)        # 黄色 — 地速
 
 
def compute_vector_endpoint(
    origin_east: float,
    origin_north: float,
    speed: float,
    direction_deg: float,
    scale: float = 1.0,
) -> QPointF:
    """
    计算速度矢量的终点（场景坐标）
 
    输入约定：
        origin_east, origin_north: 起点 EN 坐标
        speed: 速度大小 (m/s)
        direction_deg: 速度方向（航空标准，度）
        scale: 矢量缩放（m → 场景像素）
 
    输出：
        终点 QPointF（场景坐标）
    """
    rad = math.radians(direction_deg)
    length = speed * scale * 5  # 缩放因子：5 像素 per m/s per scale
    de = length * math.sin(rad)
    dn = length * math.cos(rad)
    return QPointF(origin_east + de, -(origin_north + dn))
 
 
def compute_airspeed_endpoint(
    origin_east: float,
    origin_north: float,
    airspeed: float,
    heading_deg: float,
    scale: float = 1.0,
) -> QPointF:
    """空速矢量终点"""
    return compute_vector_endpoint(origin_east, origin_north, airspeed, heading_deg, scale)
 
 
def compute_wind_endpoint(
    origin_east: float,
    origin_north: float,
    wind_speed: float,
    wind_direction_deg: float,
    scale: float = 1.0,
) -> QPointF:
    """风速矢量终点（风的去向 = 风向 + 180°）"""
    blow_to = (wind_direction_deg + 180.0) % 360.0
    return compute_vector_endpoint(origin_east, origin_north, wind_speed, blow_to, scale)
 
 
def compute_ground_endpoint(
    origin_east: float,
    origin_north: float,
    ground_speed_east: float,
    ground_speed_north: float,
    scale: float = 1.0,
) -> QPointF:
    """地速矢量终点"""
    speed = math.sqrt(ground_speed_east**2 + ground_speed_north**2)
    if speed < 1e-9:
        return QPointF(origin_east, -origin_north)
    # 地速方向 = atan2(east, north)
    direction = math.degrees(math.atan2(ground_speed_east, ground_speed_north))
    if direction < 0:
        direction += 360
    return compute_vector_endpoint(origin_east, origin_north, speed, direction, scale)
