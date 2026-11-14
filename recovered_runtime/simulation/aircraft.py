"""
无人机飞行状态模型，保存位置、航向、速度及轨迹记录。








"""
 
import math
from core.coordinate import Waypoint
from simulation.flight_mode import FlightMode
 
 
class Aircraft:
    """
    无人机状态模型
 
    Attributes:
        position_east, position_north: 当前位置 (E/N 坐标)
        heading: 当前航向角 (航空标准, 0-360°)
        airspeed: 空速 (m/s)
        ground_speed: 地速 (m/s)
        track_angle: 实际航迹角 (0-360°)
        drift_angle: 偏流角 (航迹-航向)
        mode: 飞行模式 (HEADING_HOLD / TRACK_HOLD)
        target_wp_index: 当前飞向的航点索引
        speed_east, speed_north: 地速分量
        wind_east, wind_north: 风速分量
    """
 
    def __init__(self, airspeed: float = 10.0):
        self.position_east: float = 0.0
        self.position_north: float = 0.0
        self.heading: float = 0.0
        self.airspeed: float = airspeed
        self.ground_speed: float = 0.0
        self.track_angle: float = 0.0
        self.drift_angle: float = 0.0
        self.mode: FlightMode = FlightMode.HEADING_HOLD
        self.target_wp_index: int = 0
        self.speed_east: float = 0.0
        self.speed_north: float = 0.0
        self.wind_east: float = 0.0
        self.wind_north: float = 0.0
 
    def reset(self, start_wp: Waypoint = None):
        """重置无人机到起点"""
        if start_wp:
            self.position_east = start_wp.east
            self.position_north = start_wp.north
        else:
            self.position_east = 0.0
            self.position_north = 0.0
        self.heading = 0.0
        self.ground_speed = 0.0
        self.track_angle = 0.0
        self.drift_angle = 0.0
        self.target_wp_index = 0
        self.speed_east = 0.0
        self.speed_north = 0.0
        self.wind_east = 0.0
        self.wind_north = 0.0
 
    @property
    def position(self) -> tuple:
        return (self.position_east, self.position_north)
 
    def state_dict(self) -> dict:
        """返回当前状态字典"""
        return {
            "position_east": self.position_east,
            "position_north": self.position_north,
            "heading": self.heading,
            "airspeed": self.airspeed,
            "ground_speed": self.ground_speed,
            "track_angle": self.track_angle,
            "drift_angle": self.drift_angle,
            "mode": self.mode.value,
            "mode_label": self.mode.label(),
            "speed_east": self.speed_east,
            "speed_north": self.speed_north,
            "wind_east": self.wind_east,
            "wind_north": self.wind_north,
            "target_wp_index": self.target_wp_index,
        }
