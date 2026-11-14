"""
任务航线的航点管理与 JSON 保存、加载。


"""
 
import json
from typing import List, Optional
from .coordinate import Waypoint, WaypointType
 
 
class Mission:
    """
    飞行任务类
 
    管理一组有序航点，提供任务的保存和加载功能。
 
    航点顺序约定：
        起飞点 → WP1 → WP2 → ... → 降落点
 
    Attributes:
        name: 任务名称
        waypoints: 航点列表（有序）
    """
 
    def __init__(self, name: str = "未命名任务"):
        self.name: str = name
        self.waypoints: List[Waypoint] = []
        self.wind_direction: float = 0.0
        self.wind_speed: float = 0.0
        self.airspeed: float = 10.0
        self.flight_mode: str = "heading_hold"
 
    # ---- 航点管理 ----
 
    def add_waypoint(self, wp: Waypoint) -> None:
        """添加航点"""
        self.waypoints.append(wp)
 
    def insert_waypoint(self, index: int, wp: Waypoint) -> None:
        """在指定位置插入航点"""
        self.waypoints.insert(index, wp)
        self._reindex()
 
    def remove_waypoint(self, index: int) -> Optional[Waypoint]:
        """删除指定位置的航点，返回被删除的航点"""
        if 0 <= index < len(self.waypoints):
            removed = self.waypoints.pop(index)
            self._reindex()
            return removed
        return None
 
    def move_waypoint(self, from_index: int, to_index: int) -> bool:
        """将航点从 from_index 移动到 to_index"""
        if not (0 <= from_index < len(self.waypoints) and 0 <= to_index < len(self.waypoints)):
            return False
        wp = self.waypoints.pop(from_index)
        self.waypoints.insert(to_index, wp)
        self._reindex()
        return True
 
    def clear(self) -> None:
        """清空所有航点"""
        self.waypoints.clear()
 
    def _reindex(self) -> None:
        """重新编号所有航点"""
        for i, wp in enumerate(self.waypoints):
            wp.id = i
 
    @property
    def segment_count(self) -> int:
        """航段数量"""
        return max(0, len(self.waypoints) - 1)
 
    def get_segment(self, index: int) -> Optional[tuple]:
        """获取第 index 个航段 (起点, 终点)"""
        if 0 <= index < self.segment_count:
            return (self.waypoints[index], self.waypoints[index + 1])
        return None
 
    def get_segments(self) -> List[tuple]:
        """获取所有航段列表"""
        return [(self.waypoints[i], self.waypoints[i + 1]) for i in range(self.segment_count)]
 
    # ---- 序列化 ----
 
    def to_dict(self) -> dict:
        return {
            "version": "1.0",
            "mission_name": self.name,
            "waypoints": [wp.to_dict() for wp in self.waypoints],
            "wind_direction": self.wind_direction,
            "wind_speed": self.wind_speed,
            "airspeed": self.airspeed,
            "flight_mode": self.flight_mode,
        }
 
    def to_json(self, indent: int = 2) -> str:
        """序列化为 JSON 字符串"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)
 
    @classmethod
    def from_dict(cls, data: dict) -> "Mission":
        mission = cls(name=data.get("mission_name", "未命名任务"))
        for wp_data in data.get("waypoints", []):
            mission.add_waypoint(Waypoint.from_dict(wp_data))
        mission.wind_direction = data.get("wind_direction", 0.0)
        mission.wind_speed = data.get("wind_speed", 0.0)
        mission.airspeed = data.get("airspeed", 10.0)
        mission.flight_mode = data.get("flight_mode", "heading_hold")
        return mission
 
    @classmethod
    def from_json(cls, json_str: str) -> "Mission":
        """从 JSON 字符串反序列化"""
        return cls.from_dict(json.loads(json_str))
 
    # ---- 文件操作 ----
 
    def save(self, filepath: str) -> None:
        """保存任务到 JSON 文件"""
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(self.to_json())
        except (OSError, IOError) as e:
            raise IOError(f"任务保存失败: {e}") from e
 
    @classmethod
    def load(cls, filepath: str) -> "Mission":
        """从 JSON 文件加载任务"""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return cls.from_json(f.read())
        except (OSError, IOError, json.JSONDecodeError) as e:
            raise IOError(f"任务加载失败: {e}") from e
 
    def __len__(self) -> int:
        return len(self.waypoints)
 
    def __repr__(self) -> str:
        return f"Mission(name='{self.name}', waypoints={len(self.waypoints)})"
