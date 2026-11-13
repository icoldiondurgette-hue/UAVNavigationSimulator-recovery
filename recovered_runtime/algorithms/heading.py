"""
航向角计算。
北向为 0°、东向为 90°，角度顺时针增加。
E/N 坐标中通过 atan2(ΔE, ΔN) 求航空航向。











"""
 
import math
 
 
def heading_angle(e_start: float, n_start: float, e_end: float, n_end: float) -> float:
    """
    按航空航向定义计算起终点之间的航段方向。
 
    使用 E/N 坐标系，atan2(ΔE, ΔN) 直接给出从正北顺时针的角，
    结果归一化到 [0°, 360°)。
 
    输入约定：
        e_start, n_start: 起点 E/N 坐标
        e_end, n_end: 终点 E/N 坐标
 
    输出：
        航向角（度），范围 0° ~ 360°
 
    方向核对：
        North:  heading_angle(0,0, 0,1)  → 0°
        East:   heading_angle(0,0, 1,0)  → 90°
        South:  heading_angle(0,0, 0,-1) → 180°
        West:   heading_angle(0,0, -1,0) → 270°
        NE:     heading_angle(0,0, 1,1)  → 45°
    """
    de = e_end - e_start
    dn = n_end - n_start
 
    # atan2(ΔE, ΔN) 返回弧度，范围为 [-π, π]
    angle_rad = math.atan2(de, dn)
 
    # 将 atan2 的弧度结果换算为航空航向角。
    angle_deg = math.degrees(angle_rad)
 
    # 归一化到 [0°, 360°)
    if angle_deg < 0:
        angle_deg += 360.0
 
    return angle_deg
 
 
def heading_angle_between_waypoints(wp_start, wp_end) -> float:
    """
    返回两个航点之间的航空航向角。
 
    输入约定：
        wp_start: 起点 Waypoint
        wp_end: 终点 Waypoint
 
    输出：
        航向角（度），范围 0° ~ 360°
    """
    return heading_angle(wp_start.east, wp_start.north, wp_end.east, wp_end.north)
 
 
def heading_to_vector(heading_deg: float) -> tuple:
    """
    将航向角转换为 E/N 单位方向向量。
 
    输入约定：
        heading_deg: 航向角（度）
 
    输出：
        (east_component, north_component) 单位向量
    """
    rad = math.radians(heading_deg)
    return (math.sin(rad), math.cos(rad))
 
 
def vector_to_heading(east: float, north: float) -> float:
    """
    将 E/N 方向向量换算为航向角。
 
    输入约定：
        east: 东向分量
        north: 北向分量
 
    输出：
        航向角（度），范围 0° ~ 360°
    """
    return heading_angle(0, 0, east, north)
 
 
def angle_difference(angle1: float, angle2: float) -> float:
    """
    返回两个航向角的最小夹角，范围 0°~180°。
 
    输入约定：
        angle1, angle2: 航向角（度）
 
    输出：
        最小角度差（度），范围 0° ~ 180°
    """
    diff = abs(angle1 - angle2) % 360.0
    if diff > 180.0:
        diff = 360.0 - diff
    return diff
 
 
def normalize_angle(angle_deg: float) -> float:
    """
    将角度归一化到 [0°, 360°)。
 
    输入约定：
        angle_deg: 任意角度（度）
 
    输出：
        归一化后的角度（度）
    """
    return angle_deg % 360.0
