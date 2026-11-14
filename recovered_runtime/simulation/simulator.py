"""
任务航线飞行仿真，协调航段推进、风场和飞行模式。









"""
 
import math
from typing import List, Optional
from core.coordinate import Waypoint
from simulation.aircraft import Aircraft
from simulation.flight_mode import FlightMode
from algorithms.heading import heading_angle
from algorithms.wind import wind_vector, compute_ground_velocity, compute_heading_correction
 
 
class Simulator:
    """
    飞行仿真引擎
 
    Usage:
        sim = Simulator(waypoints, aircraft, wind_dir=90, wind_speed=5, dt=0.1)
        for step in range(N):
            sim.step()
            print(sim.aircraft.position)
 
    Attributes:
        waypoints: 任务航点列表
        aircraft: 无人机模型
        wind_direction: 风向（气象学定义，度）
        wind_speed: 风速（m/s）
        dt: 时间步长（秒）
        running: 仿真是否运行中
        finished: 仿真是否已结束
        current_wp_index: 当前飞向的航点索引
        elapsed_time: 已运行时间
        step_count: 已执行步数
        trajectory: 实际轨迹点列表 [(e,n), ...]
        planned_trajectory: 规划轨迹点列表
    """
 
    MAX_STEPS = 100000
 
    def __init__(
        self,
        waypoints: List[Waypoint],
        aircraft: Aircraft,
        wind_direction: float = 0.0,
        wind_speed: float = 0.0,
        dt: float = 0.1,
        max_steps: int = None,
    ):
        self.waypoints = waypoints
        self.aircraft = aircraft
        self.wind_direction = wind_direction
        self.wind_speed = wind_speed
        self.dt = dt
        self.max_steps = max(1, max_steps if max_steps is not None else self.MAX_STEPS)
 
        self.running = False
        self.finished = False
        self.current_wp_index = 0
        self.elapsed_time = 0.0
        self.step_count = 0
        self._segment_heading: Optional[float] = None
 
        # 轨迹记录
        self.trajectory: List[tuple] = []
        self.planned_trajectory: List[tuple] = []
 
    def reset(self):
        """重置仿真到起点"""
        self.running = False
        self.finished = False
        self.current_wp_index = 0
        self.elapsed_time = 0.0
        self.step_count = 0
        self.trajectory.clear()
        self.planned_trajectory.clear()
 
        if self.waypoints:
            wp = self.waypoints[0]
            self.aircraft.reset(wp)
            self.trajectory.append((wp.east, wp.north))
        else:
            self.aircraft.reset()
        self._set_segment_heading()
 
    def _set_segment_heading(self):
        """缓存当前航段初始航向，供 Heading Hold 固定机头方向。"""
        if self.current_wp_index < len(self.waypoints) - 1:
            wp_current = self.waypoints[self.current_wp_index]
            wp_next = self.waypoints[self.current_wp_index + 1]
            self._segment_heading = heading_angle(
                wp_current.east, wp_current.north,
                wp_next.east, wp_next.north,
            )
        else:
            self._segment_heading = None
 
    def start(self):
        """开始仿真"""
        if not self.waypoints or len(self.waypoints) < 2:
            return
        self.reset()
        self._build_planned_trajectory()
        self.running = True
 
    def pause(self):
        self.running = False
 
    def resume(self):
        if not self.finished:
            self.running = True
 
    def step(self) -> bool:
        """
        执行一个时间步
 
        输出：
            True 若仿真仍在进行，False 若已结束
        """
        if not self.running or self.finished:
            return False
 
        if self.current_wp_index >= len(self.waypoints) - 1:
            self.finished = True
            self.running = False
            return False
 
        ac = self.aircraft
        wp_current = self.waypoints[self.current_wp_index]
        wp_next = self.waypoints[self.current_wp_index + 1]
 
        # ---- 计算目标航向 ----
        target_heading = heading_angle(
            ac.position_east, ac.position_north,
            wp_next.east, wp_next.north,
        )
 
        if ac.mode == FlightMode.HEADING_HOLD:
            # 航向保持：当前航段内维持初始航向，风只影响实际航迹。
            ac.heading = self._segment_heading if self._segment_heading is not None else target_heading
        elif ac.mode == FlightMode.TRACK_HOLD:
            # 航迹保持：修正航向以抵消风的影响
            correction = compute_heading_correction(
                target_heading, self.wind_direction,
                self.wind_speed, ac.airspeed,
            )
            ac.heading = correction["corrected_heading"]
 
        # ---- 计算地速 ----
        gv = compute_ground_velocity(
            ac.airspeed, ac.heading,
            self.wind_direction, self.wind_speed,
        )
 
        ac.ground_speed = gv["ground_speed"]
        ac.track_angle = gv["track_angle"]
        ac.drift_angle = gv["drift_angle"]
        ac.speed_east = gv["ground_east"]
        ac.speed_north = gv["ground_north"]
        ac.wind_east = gv["wind_east"]
        ac.wind_north = gv["wind_north"]
 
        # ---- 更新位置 ----
        previous_east = ac.position_east
        previous_north = ac.position_north
        ac.position_east += ac.speed_east * self.dt
        ac.position_north += ac.speed_north * self.dt
        self.elapsed_time += self.dt
        self.step_count += 1
 
        # 记录轨迹
        self.trajectory.append(ac.position)
 
        # ---- 检查是否到达航点 ----
        dist_to_target = math.sqrt(
            (ac.position_east - wp_next.east) ** 2 +
            (ac.position_north - wp_next.north) ** 2
        )
        # 除距离阈值外，还要检测是否沿当前航段越过了目标点。
        # 这能避免高速、强顺风或短航段时单步跨过航点而永久运行。
        segment_east = wp_next.east - wp_current.east
        segment_north = wp_next.north - wp_current.north
        segment_len_sq = segment_east ** 2 + segment_north ** 2
        passed_target = False
        if segment_len_sq > 1e-9:
            previous_projection = (
                (previous_east - wp_current.east) * segment_east
                + (previous_north - wp_current.north) * segment_north
            ) / segment_len_sq
            current_projection = (
                (ac.position_east - wp_current.east) * segment_east
                + (ac.position_north - wp_current.north) * segment_north
            ) / segment_len_sq
            passed_target = previous_projection < 1.0 <= current_projection
 
        if dist_to_target < 2.0 or passed_target:  # 2 米内或已越过航点
            ac.position_east = wp_next.east
            ac.position_north = wp_next.north
            self.trajectory.append(ac.position)
            self.current_wp_index += 1
            self._set_segment_heading()
 
            if self.current_wp_index >= len(self.waypoints) - 1:
                self.finished = True
                self.running = False
 
        if self.running and self.step_count >= self.max_steps:
            self.finished = True
            self.running = False
 
        return self.running
 
    def step_until_finished(self, max_steps: int = 10000) -> int:
        """连续推进直到仿真结束"""
        steps = 0
        while self.running and steps < max_steps:
            self.step()
            steps += 1
        return steps
 
    def _build_planned_trajectory(self):
        """构建规划轨迹（航段端点连线）"""
        self.planned_trajectory.clear()
        for wp in self.waypoints:
            self.planned_trajectory.append((wp.east, wp.north))
