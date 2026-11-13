"""
教学实验定义 —— 8 个实验的完整数据
 
每个实验包含：ID、名称、难度、目标、知识点、参数、步骤。
实验参数将通过 experiment_runner.py 加载到 Phase 4 Simulator。
"""
 
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from core.coordinate import WaypointType
 
 
@dataclass
class ExperimentStep:
    """实验步骤"""
    step_num: int
    title: str
    description: str
    action: str = ""  # "set_param" / "run_sim" / "observe"
 
 
@dataclass
class ExperimentDefinition:
    """教学实验定义"""
    exp_id: int            # 唯一编号 1-8
    title: str             # 实验名称
    difficulty: str        # 基础 / 进阶 / 综合
    objective: str         # 实验目标
    knowledge_tags: List[str] = field(default_factory=list)
    params: Dict[str, Any] = field(default_factory=dict)
    steps: List[ExperimentStep] = field(default_factory=list)
 
    def to_dict(self) -> dict:
        return {
            "exp_id": self.exp_id,
            "title": self.title,
            "difficulty": self.difficulty,
            "objective": self.objective,
            "knowledge_tags": self.knowledge_tags,
            "params": self.params,
            "steps": [(s.step_num, s.title, s.description) for s in self.steps],
        }
 
 
# ================================================================
# 8 个实验定义
# ================================================================
 
EXPERIMENTS: List[ExperimentDefinition] = []
 
 
def _build_experiments() -> List[ExperimentDefinition]:
    return [
        # ---- 实验1：基本方向与航向角 ----
        ExperimentDefinition(
            exp_id=1,
            title="基本方向与航向角",
            difficulty="基础",
            objective="理解 N/E/S/W 与航空航向角的关系，验证八个基本方向的航向角计算。",
            knowledge_tags=["航向角", "基本方向"],
            params={
                "waypoints": [
                    {"type": "takeoff", "east": 0, "north": 0},
                    {"type": "waypoint", "east": 0, "north": 100},     # 北 0°
                    {"type": "waypoint", "east": 100, "north": 100},   # 东北 45°
                    {"type": "waypoint", "east": 100, "north": 0},     # 东 90°
                    {"type": "waypoint", "east": 100, "north": -100},  # 东南 135°
                    {"type": "waypoint", "east": 0, "north": -100},    # 南 180°
                    {"type": "waypoint", "east": -100, "north": -100},  # 西南 225°
                    {"type": "waypoint", "east": -100, "north": 0},    # 西 270°
                    {"type": "landing", "east": -100, "north": 100},   # 西北 315°
                ],
