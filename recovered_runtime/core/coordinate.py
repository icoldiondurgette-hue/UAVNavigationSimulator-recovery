"""
航点数据模型。
E 向东、N 向北，坐标单位为米。
















"""
 
import math
from enum import Enum
from dataclasses import dataclass
 
 
class WaypointType(Enum):
    """航点类型"""
    TAKEOFF = "takeoff"    # 起飞点
    WAYPOINT = "waypoint"  # 普通航点
    LANDING = "landing"    # 降落点
 
 
@dataclass
class Waypoint:
    """
    航点数据类
 
    Attributes:
        id: 航点编号（唯一标识）
        type: 航点类型（TAKEOFF / WAYPOINT / LANDING）
        east: E 坐标（东向，单位：米）
        north: N 坐标（北向，单位：米）
        altitude: 高度（单位：米，可选）
        label: 航点标签（可选）
    """
    id: int
    type: WaypointType
    east: float
    north: float
    altitude: float = 0.0
    label: str = ""
 
    def __repr__(self) -> str:
        return (f"Waypoint(id={self.id}, type={self.type.value}, "
                f"E={self.east:.1f}, N={self.north:.1f}, alt={self.altitude:.1f})")
 
    def to_dict(self) -> dict:
        """序列化为字典"""
        return {
            "id": self.id,
            "type": self.type.value,
            "east": self.east,
            "north": self.north,
            "altitude": self.altitude,
            "label": self.label,
        }
 
    @classmethod
    def from_dict(cls, data: dict) -> "Waypoint":
        """从字典反序列化"""
        return cls(
            id=data["id"],
            type=WaypointType(data["type"]),
            east=data["east"],
            north=data["north"],
            altitude=data.get("altitude", 0.0),
            label=data.get("label", ""),
        )
 
    @property
    def position(self) -> tuple:
        """返回 (east, north) 坐标元组"""
        return (self.east, self.north)
