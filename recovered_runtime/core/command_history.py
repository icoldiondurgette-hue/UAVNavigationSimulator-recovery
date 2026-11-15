"""
撤销/重做系统 —— Command 模式
 
支持操作：
    - 新增航点 (AddWaypoint)
    - 删除航点 (DeleteWaypoint)
    - 移动航点 (MoveWaypoint)
    - 修改坐标 (EditWaypointCoords)
 
快捷键：Ctrl+Z 撤销, Ctrl+Y 重做
"""
 
from abc import ABC, abstractmethod
from typing import List, Optional
from core.coordinate import Waypoint
from core.mission import Mission
 
 
class Command(ABC):
    """命令抽象基类"""
 
    @abstractmethod
    def execute(self) -> None:
        """执行命令"""
        pass
 
    @abstractmethod
    def undo(self) -> None:
        """撤销命令"""
        pass
 
    def description(self) -> str:
        return "操作"
 
 
class AddWaypointCommand(Command):
    """新增航点命令"""
 
    def __init__(self, mission: Mission, waypoint: Waypoint,
                 on_add=None, on_remove=None):
        self._mission = mission
        self._waypoint = waypoint
        self._inserted_index = -1
        self._on_add = on_add
        self._on_remove = on_remove
 
    def execute(self):
        existing_ids = {wp.id for wp in self._mission.waypoints}
        if self._waypoint.id in existing_ids:
            self._waypoint.id = max(existing_ids, default=-1) + 1
        self._mission.add_waypoint(self._waypoint)
        self._inserted_index = len(self._mission.waypoints) - 1
        if self._on_add:
            self._on_add(self._waypoint)
 
    def undo(self):
        index = next((i for i, wp in enumerate(self._mission.waypoints)
                      if wp is self._waypoint), -1)
        if index >= 0:
            waypoint_id = self._waypoint.id
            self._mission.remove_waypoint(index)
            if self._on_remove:
                self._on_remove(waypoint_id)
 
    def description(self):
        return f"添加航点 {self._waypoint.label or self._waypoint.id}"
 
 
class DeleteWaypointCommand(Command):
    """删除航点命令"""
 
    def __init__(self, mission: Mission, index: int,
                 on_remove=None, on_add=None):
        self._mission = mission
        self._index = index
        self._removed_wp: Optional[Waypoint] = None
        self._on_remove = on_remove
        self._on_add = on_add
 
    def execute(self):
        self._removed_wp = self._mission.remove_waypoint(self._index)
        if self._on_remove:
            self._on_remove(self._removed_wp.id if self._removed_wp else -1)
 
    def undo(self):
        if self._removed_wp:
            self._mission.insert_waypoint(self._index, self._removed_wp)
            if self._on_add:
                self._on_add(self._removed_wp)
 
    def description(self):
        return f"删除航点"
 
 
class MoveWaypointCommand(Command):
    """移动航点命令（拖动）"""
 
    def __init__(self, waypoint: Waypoint,
                 old_east: float, old_north: float,
                 new_east: float, new_north: float):
        self._waypoint = waypoint
        self._old_east = old_east
        self._old_north = old_north
        self._new_east = new_east
        self._new_north = new_north
 
    def execute(self):
        self._waypoint.east = self._new_east
        self._waypoint.north = self._new_north
 
    def undo(self):
        self._waypoint.east = self._old_east
        self._waypoint.north = self._old_north
 
    def description(self):
        return f"移动航点"
 
 
class EditWaypointCommand(Command):
    """编辑航点坐标命令（属性面板修改）"""
 
    def __init__(self, waypoint: Waypoint,
                 old_east: float, old_north: float,
                 new_east: float, new_north: float):
        self._waypoint = waypoint
        self._old_east = old_east
        self._old_north = old_north
        self._new_east = new_east
        self._new_north = new_north
 
    def execute(self):
        self._waypoint.east = self._new_east
        self._waypoint.north = self._new_north
 
    def undo(self):
        self._waypoint.east = self._old_east
        self._waypoint.north = self._old_north
 
    def description(self):
        return f"编辑坐标"
 
 
class ClearMissionCommand(Command):
    """清空任务命令"""
 
    def __init__(self, mission: Mission, on_clear=None, on_restore=None):
        self._mission = mission
        self._saved_waypoints: List[Waypoint] = []
        self._saved_name = mission.name
        self._on_clear = on_clear
        self._on_restore = on_restore
 
    def execute(self):
        self._saved_waypoints = list(self._mission.waypoints)
        self._mission.clear()
        if self._on_clear:
            self._on_clear()
 
    def undo(self):
        self._mission.name = self._saved_name
        for wp in self._saved_waypoints:
            self._mission.add_waypoint(wp)
        if self._on_restore:
            self._on_restore()
 
    def description(self):
        return "清空任务"
 
 
class CommandHistory:
    """
    命令历史管理器
 
    支持撤销/重做，维护最大历史深度。
    """
 
    MAX_HISTORY = 50
 
    def __init__(self):
        self._undo_stack: List[Command] = []
        self._redo_stack: List[Command] = []
 
    def execute(self, command: Command) -> None:
        """执行命令并记录"""
        command.execute()
        self._undo_stack.append(command)
        self._redo_stack.clear()
        # 限制历史深度
        if len(self._undo_stack) > self.MAX_HISTORY:
            self._undo_stack.pop(0)
 
    def undo(self) -> bool:
        """撤销最近操作"""
        if not self._undo_stack:
            return False
        cmd = self._undo_stack.pop()
        cmd.undo()
        self._redo_stack.append(cmd)
        return True
 
    def redo(self) -> bool:
        """重做最近撤销"""
        if not self._redo_stack:
            return False
        cmd = self._redo_stack.pop()
        cmd.execute()
        self._undo_stack.append(cmd)
        return True
 
    @property
    def can_undo(self) -> bool:
        return len(self._undo_stack) > 0
 
    @property
    def can_redo(self) -> bool:
        return len(self._redo_stack) > 0
 
    def undo_description(self) -> str:
        if self._undo_stack:
            return self._undo_stack[-1].description()
        return ""
 
    def redo_description(self) -> str:
        if self._redo_stack:
            return self._redo_stack[-1].description()
        return ""
 
    def clear(self):
        self._undo_stack.clear()
        self._redo_stack.clear()
