"""
飞行模式定义
 
两种模式：
    HEADING_HOLD — 航向保持：机头方向固定，实际轨迹受风偏移
    TRACK_HOLD  — 航迹保持：自动修正航向以保持预定航迹
"""
 
from enum import Enum
 
 
class FlightMode(Enum):
    """飞行模式"""
    HEADING_HOLD = "heading_hold"  # 航向保持
    TRACK_HOLD = "track_hold"      # 航迹保持
 
    def label(self) -> str:
        labels = {
            FlightMode.HEADING_HOLD: "航向保持",
            FlightMode.TRACK_HOLD: "航迹保持",
        }
        return labels.get(self, "Unknown")
 
    def description(self) -> str:
        descs = {
            FlightMode.HEADING_HOLD: "保持机头方向不变，风使实际轨迹偏移",
            FlightMode.TRACK_HOLD: "自动修正航向，保持沿预定航线飞行",
        }
        return descs.get(self, "Unknown")
