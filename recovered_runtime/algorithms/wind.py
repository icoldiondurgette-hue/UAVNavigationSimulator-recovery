"""
风场与速度矢量计算。
风向表示风从哪里吹来；换算为去向后与空速叠加得到地速。








"""
 
import math
 
 
def wind_vector(wind_direction_deg: float, wind_speed: float) -> tuple:
    """
    按气象风向换算风速的 E/N 分量。
 
    气象风向 = 风吹来的方向
    风实际吹向 = 风向 + 180°
 
    输入约定：
        wind_direction_deg: 风向（度，气象学定义：风从哪里来）
        wind_speed: 风速（米/秒）
 
    输出：
        (wind_east, wind_north) 风速矢量分量
    """
    # 风吹向的方向 = 风向 + 180°
    blow_to_deg = (wind_direction_deg + 180.0) % 360.0
    rad = math.radians(blow_to_deg)
    wind_east = wind_speed * math.sin(rad)
    wind_north = wind_speed * math.cos(rad)
    return (wind_east, wind_north)
 
 
def airspeed_vector(airspeed: float, heading_deg: float) -> tuple:
    """
    按机头航向换算无人机空速的 E/N 分量。
 
    输入约定：
        airspeed: 空速（米/秒）
        heading_deg: 航向角（度，机头指向）
 
    输出：
        (airspeed_east, airspeed_north) 空速矢量分量
    """
    rad = math.radians(heading_deg)
    air_east = airspeed * math.sin(rad)
    air_north = airspeed * math.cos(rad)
    return (air_east, air_north)
 
 
def compute_ground_velocity(
    airspeed: float,
    heading_deg: float,
    wind_direction_deg: float,
    wind_speed: float,
) -> dict:
    """
    叠加空速和风速，得到地速、航迹角和偏流角。
 
    这是风场仿真的核心函数。
 
    输入约定：
        airspeed: 无人机空速（米/秒）
        heading_deg: 无人机航向角（度，机头方向）
        wind_direction_deg: 风向（度，气象学定义）
        wind_speed: 风速（米/秒）
 
    输出：
        {
            "airspeed": 空速大小,
            "airspeed_heading": 航向角,
            "airspeed_east": 空速东分量,
            "airspeed_north": 空速北分量,
            "wind_speed": 风速大小,
            "wind_direction": 风向,
            "wind_east": 风速东分量,
            "wind_north": 风速北分量,
            "ground_speed": 地速大小,
            "track_angle": 实际航迹角（度）,
            "ground_east": 地速东分量,
            "ground_north": 地速北分量,
            "drift_angle": 偏流角（度，正值=向右偏）,
        }
    """
    # 机头方向上的空速分量。
    air_e, air_n = airspeed_vector(airspeed, heading_deg)
 
    # 按气象来风换算后的风速分量。
    wind_e, wind_n = wind_vector(wind_direction_deg, wind_speed)
 
    # 地速矢量 = 空速 + 风速
    ground_e = air_e + wind_e
    ground_n = air_n + wind_n
 
    # 合成后的地速大小。
    ground_speed = math.sqrt(ground_e * ground_e + ground_n * ground_n)
 
    # 实际航迹角（地速方向）
    if ground_speed < 1e-9:
        track_angle = heading_deg  # 近似无运动时保持航向
    else:
        track_rad = math.atan2(ground_e, ground_n)
        track_angle = math.degrees(track_rad)
        if track_angle < 0:
            track_angle += 360.0
 
    # 偏流角 = 航迹角 - 航向角（正值表示实际轨迹偏右）
    drift_angle = track_angle - heading_deg
    if drift_angle > 180.0:
        drift_angle -= 360.0
    elif drift_angle < -180.0:
        drift_angle += 360.0
 
    return {
        "airspeed": airspeed,
        "airspeed_heading": heading_deg,
        "airspeed_east": air_e,
        "airspeed_north": air_n,
        "wind_speed": wind_speed,
        "wind_direction": wind_direction_deg,
        "wind_east": wind_e,
        "wind_north": wind_n,
        "ground_speed": ground_speed,
        "track_angle": track_angle,
        "ground_east": ground_e,
        "ground_north": ground_n,
        "drift_angle": drift_angle,
    }
 
 
def compute_heading_correction(
    desired_track_deg: float,
    wind_direction_deg: float,
    wind_speed: float,
    airspeed: float,
) -> dict:
    """
    计算航迹保持所需的修正航向。
 
    在有风条件下，无人机需将机头偏向上风方向以抵消风的影响。
 
    输入约定：
        desired_track_deg: 期望的航迹角（度）
        wind_direction_deg: 风向（度，气象学定义）
        wind_speed: 风速（米/秒）
        airspeed: 空速（米/秒）
 
    输出：
        {
            "corrected_heading": 修正后的航向角（度）,
            "correction_angle": 修正角度（度）,
            "ground_speed": 沿期望航迹的地速,
            "feasible": 是否可行（风太强可能导致无法保持航迹）,
        }
    """
    # 按气象来风换算后的风速分量。
    wind_e, wind_n = wind_vector(wind_direction_deg, wind_speed)
 
    # 预定航迹在 E/N 平面上的单位方向。
    track_rad = math.radians(desired_track_deg)
    track_e = math.sin(track_rad)
    track_n = math.cos(track_rad)
 
    # 风速在期望航迹垂直方向的分量
    # 垂直单位矢量（右转90°）
    perp_e = track_n   # cos(θ+90°) = -sin(θ), 但右转90°: (cos, sin) → (-sin, cos)
    perp_n = -track_e  # 实际上是 rotated 90° clockwise
 
    # 风速在垂直方向的分量
    wind_cross = wind_e * perp_e + wind_n * perp_n
 
    # 由侧风分量反算航向修正角。
    # sin(correction) = wind_cross / airspeed
    ratio = wind_cross / airspeed
    if abs(ratio) > 1.0:
        # 风太强，无法完全抵消
        feasible = False
        correction_rad = math.asin(1.0 if ratio > 0 else -1.0)
    else:
        feasible = True
        correction_rad = math.asin(ratio)
 
    correction_deg = math.degrees(correction_rad)
 
    # 修正后的航向 = 期望航迹 - 修正角（机头向上风方向偏）
    corrected_heading = desired_track_deg - correction_deg
    corrected_heading = corrected_heading % 360.0
 
    # 修正后投影到预定航迹方向的地速。
    wind_along = wind_e * track_e + wind_n * track_n
    ground_speed = airspeed * math.cos(correction_rad) + wind_along
    if ground_speed < 0:
        ground_speed = 0.0
        feasible = False
 
    return {
        "corrected_heading": corrected_heading,
        "correction_angle": correction_deg,
        "ground_speed": ground_speed,
        "feasible": feasible,
    }
 
 
def classify_wind_effect(wind_direction_deg: float, heading_deg: float) -> str:
    """
    按相对机头的来风方向区分逆风、顺风和左右侧风。
 
    输入约定：
        wind_direction_deg: 风向（度，气象学定义）
        heading_deg: 航向角（度）
 
    输出：
        "headwind"（逆风）, "tailwind"（顺风）,
        "crosswind_left"（左侧风）, "crosswind_right"（右侧风）
    """
    # 相对风向角 = (风向 - 航向)，即风相对于机头的角度
    relative = (wind_direction_deg - heading_deg) % 360.0
 
    if relative < 22.5 or relative > 337.5:
        return "headwind"
    elif 157.5 < relative < 202.5:
        return "tailwind"
    elif relative <= 180.0:
        return "crosswind_right"
    else:
        return "crosswind_left"
