"""
航段轨迹仿真。
航向保持固定机头方向，航迹保持按风场修正航向。



"""
 
import math
import numpy as np
from .heading import heading_angle, normalize_angle
from .wind import compute_ground_velocity, compute_heading_correction
 
 
class TrajectoryMode:
    """轨迹模式常量"""
    HEADING_HOLD = "heading_hold"  # 航向保持
    TRACK_HOLD = "track_hold"      # 航迹保持
 
 
def simulate_segment(
    start_east: float,
    start_north: float,
    end_east: float,
    end_north: float,
    airspeed: float,
    wind_direction_deg: float,
    wind_speed: float,
    mode: str = TrajectoryMode.HEADING_HOLD,
    dt: float = 0.1,
) -> dict:
    """
    模拟无人机在单个航段上的飞行轨迹
 
    在航向保持模式下，无人机保持机头对准目标方向，风使其轨迹偏移。
    在航迹保持模式下，无人机不断修正航向以沿预设航线飞行。
 
    输入约定：
        start_east, start_north: 起点坐标
        end_east, end_north: 终点坐标
        airspeed: 空速（米/秒）
        wind_direction_deg: 风向（度，气象学定义）
        wind_speed: 风速（米/秒）
        mode: "heading_hold" 或 "track_hold"
        dt: 时间步长（秒）
 
    输出：
        {
            "positions": [(e, n), ...]  实际位置序列,
            "planned_path": [(e, n), ...]  规划航线,
            "mode": 仿真模式,
            "total_time": 总飞行时间,
            "final_position": (e, n),
        }
    """
    target_heading = heading_angle(start_east, start_north, end_east, end_north)
 
    positions = [(start_east, start_north)]
    planned_path = [(start_east, start_north), (end_east, end_north)]
 
    current_e, current_n = start_east, start_north
    current_heading = target_heading
    total_time = 0.0
 
    # 原计划航段长度，用于设置仿真上限。
    segment_length = math.sqrt((end_east - start_east) ** 2 + (end_north - start_north) ** 2)
 
    # 最大仿真时间（防止无限循环）
    max_time = segment_length / max(airspeed * 0.1, 0.1)  # 至少留一些余量
    if wind_speed > airspeed * 0.9:
        max_time *= 3  # 强风情况下给更多时间
 
    while total_time < max_time * 2:
        if mode == TrajectoryMode.HEADING_HOLD:
            # 航向保持：机头始终指向目标方向
            # 地速受风影响
            gv = compute_ground_velocity(airspeed, current_heading, wind_direction_deg, wind_speed)
            current_heading = target_heading  # 保持航向不变
        elif mode == TrajectoryMode.TRACK_HOLD:
            # 航迹保持：修正航向以沿预定航线飞行
            # 到目标的方向
            to_target_heading = heading_angle(current_e, current_n, end_east, end_north)
            correction = compute_heading_correction(
                to_target_heading, wind_direction_deg, wind_speed, airspeed
            )
            current_heading = correction["corrected_heading"]
            gv = compute_ground_velocity(airspeed, current_heading, wind_direction_deg, wind_speed)
        else:
            raise ValueError(f"Unknown mode: {mode}")
 
        # 按本次时间步的地速推进 E/N 位置。
        new_e = current_e + gv["ground_east"] * dt
        new_n = current_n + gv["ground_north"] * dt
        total_time += dt
 
        # 检查是否已飞越或到达终点
        # 使用投影判断：如果当前位置沿航段的投影已超过终点，则已到达
        seg_de = end_east - start_east
        seg_dn = end_north - start_north
        seg_len_sq = seg_de * seg_de + seg_dn * seg_dn
 
        if seg_len_sq > 1e-9:
            # 用当前位置在原航段上的投影比例判断是否越过目标。
            t_proj = ((new_e - start_east) * seg_de + (new_n - start_north) * seg_dn) / seg_len_sq
            if t_proj >= 1.0:
                # 已飞越终点，固定到终点位置
                current_e = end_east
                current_n = end_north
                positions.append((current_e, current_n))
                break
 
        current_e = new_e
        current_n = new_n
        positions.append((current_e, current_n))
 
        # 后备检查：欧几里得距离
        dist_to_target = math.sqrt(
            (current_e - end_east) ** 2 + (current_n - end_north) ** 2
        )
        if dist_to_target < 1.0:
            break
 
    return {
        "positions": positions,
        "planned_path": planned_path,
        "mode": mode,
        "total_time": total_time,
        "final_position": (current_e, current_n),
    }
 
 
def simulate_mission(
    waypoints: list,
    airspeed: float,
    wind_direction_deg: float,
    wind_speed: float,
    mode: str = TrajectoryMode.HEADING_HOLD,
    dt: float = 0.1,
) -> dict:
    """
    模拟完整任务的飞行轨迹（多航段）
 
    输入约定：
        waypoints: 有序航点列表
        airspeed: 空速（米/秒）
        wind_direction_deg: 风向（度）
        wind_speed: 风速（米/秒）
        mode: 仿真模式
        dt: 时间步长
 
    输出：
        {
            "positions": [(e, n), ...]  全部实际位置,
            "planned_paths": [[(e,n),...], ...]  各航段规划航线,
            "segment_results": [...]  各航段详细结果,
            "mode": 仿真模式,
            "total_time": 总飞行时间,
        }
    """
    all_positions = []
    all_planned = []
    segment_results = []
    total_time = 0.0
 
    for i in range(len(waypoints) - 1):
        wp_start = waypoints[i]
        wp_end = waypoints[i + 1]
 
        result = simulate_segment(
            wp_start.east, wp_start.north,
            wp_end.east, wp_end.north,
            airspeed, wind_direction_deg, wind_speed,
            mode, dt,
        )
 
        # 偏移位置序列，避免重复点
        if all_positions:
            result["positions"] = result["positions"][1:]  # 去掉第一个点（与前一段重合）
 
        all_positions.extend(result["positions"])
        all_planned.append(result["planned_path"])
        segment_results.append(result)
        total_time += result["total_time"]
 
    return {
        "positions": all_positions,
        "planned_paths": all_planned,
        "segment_results": segment_results,
        "mode": mode,
        "total_time": total_time,
    }
 
 
def compute_cross_track_error(
    position_e: float,
    position_n: float,
    waypoint_e1: float,
    waypoint_n1: float,
    waypoint_e2: float,
    waypoint_n2: float,
) -> float:
    """
    计算当前位置到航线段的垂直距离（偏航距）
 
    输入约定：
        position_e, position_n: 当前位置
        waypoint_e1, waypoint_n1: 航段起点
        waypoint_e2, waypoint_n2: 航段终点
 
    输出：
        垂直距离（米），正值表示在航线右侧
    """
    de_seg = waypoint_e2 - waypoint_e1
    dn_seg = waypoint_n2 - waypoint_n1
    seg_len = math.sqrt(de_seg ** 2 + dn_seg ** 2)
 
    if seg_len < 1e-9:
        return 0.0
 
    # 使用叉积计算垂直距离
    # cross = (P - A) × (B - A) / |B - A|
    cross = (position_e - waypoint_e1) * dn_seg - (position_n - waypoint_n1) * de_seg
    return cross / seg_len
