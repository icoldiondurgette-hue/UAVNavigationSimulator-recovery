"""
坐标转换模块 —— E/N 坐标 ↔ QGraphicsScene 场景坐标
 
从 ui/map_scene.py 提取，消除 simulation 层对 ui 层的依赖。
"""
 
from PySide6.QtCore import QPointF
 
 
def en_to_scene(east: float, north: float) -> QPointF:
    """E/N 坐标 → 场景坐标（E=x, N=-y）"""
    return QPointF(east, -north)
 
 
def scene_to_en(scene_x: float, scene_y: float) -> tuple:
    """场景坐标 → E/N 坐标"""
    return (scene_x, -scene_y)
