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
# 数据由原发布包字节码还原，并非原文件逐字恢复。
def _build_experiments():
    return [
        ExperimentDefinition(exp_id=1, title='基本方向与航向角', difficulty='基础', objective='理解 N/E/S/W 与航空航向角的关系，验证八个基本方向的航向角计算。', knowledge_tags=['航向角', '基本方向'], params={'waypoints': [{'type': 'takeoff', 'east': 0, 'north': 0}, {'type': 'waypoint', 'east': 0, 'north': 100}, {'type': 'waypoint', 'east': 100, 'north': 100}, {'type': 'waypoint', 'east': 100, 'north': 0}, {'type': 'waypoint', 'east': 100, 'north': -100}, {'type': 'waypoint', 'east': 0, 'north': -100}, {'type': 'waypoint', 'east': -100, 'north': -100}, {'type': 'waypoint', 'east': -100, 'north': 0}, {'type': 'landing', 'east': -100, 'north': 100}], 'wind_direction': 0, 'wind_speed': 0, 'airspeed': 8, 'mode': 'heading_hold'}, steps=[ExperimentStep(step_num=1, title='加载航点', description='系统自动加载 8 个方向的航点任务', action='set_param'), ExperimentStep(step_num=2, title='运行仿真', description='点击开始仿真，观察无人机沿航线飞行', action='run_sim'), ExperimentStep(step_num=3, title='观察航向角', description='在飞行状态面板查看每个航段的航向角数值', action='observe'), ExperimentStep(step_num=4, title='验证方向', description='确认 N=0°, NE=45°, E=90°, SE=135°, S=180°, SW=225°, W=270°, NW=315°', action='observe')]),
        ExperimentDefinition(exp_id=2, title='四象限航向判断', difficulty='基础', objective='根据不同的 E/N 坐标组合计算并理解航向角的象限分布。', knowledge_tags=['航向角', '象限', 'atan2'], params={'waypoints': [{'type': 'takeoff', 'east': 0, 'north': 0}, {'type': 'waypoint', 'east': 80, 'north': 120}, {'type': 'waypoint', 'east': 120, 'north': -80}, {'type': 'waypoint', 'east': -100, 'north': -60}, {'type': 'landing', 'east': -60, 'north': 100}], 'wind_direction': 0, 'wind_speed': 0, 'airspeed': 10, 'mode': 'heading_hold'}, steps=[ExperimentStep(step_num=1, title='分析航点坐标', description='观察每个航点的 E/N 坐标处于哪个象限', action='set_param'), ExperimentStep(step_num=2, title='计算航向角', description='查看各航段的 ΔE、ΔN 和对应的航向角', action='observe'), ExperimentStep(step_num=3, title='运行仿真', description='运行任务验证计算结果', action='run_sim'), ExperimentStep(step_num=4, title='总结规律', description='归纳四个象限航向角的取值范围', action='observe')]),
        ExperimentDefinition(exp_id=3, title='多航点航线分析', difficulty='基础', objective='体验完整的航点任务规划，理解航段距离、航向角和总距离的计算。', knowledge_tags=['航点', '距离', '航向角', '航线'], params={'waypoints': [{'type': 'takeoff', 'east': 0, 'north': 0}, {'type': 'waypoint', 'east': 120, 'north': 80}, {'type': 'waypoint', 'east': 300, 'north': 150}, {'type': 'waypoint', 'east': 200, 'north': 350}, {'type': 'landing', 'east': 500, 'north': 400}], 'wind_direction': 0, 'wind_speed': 0, 'airspeed': 10, 'mode': 'heading_hold'}, steps=[ExperimentStep(step_num=1, title='查看航点', description='左侧列表显示所有航点及其坐标', action='set_param'), ExperimentStep(step_num=2, title='观察航线', description='地图上自动绘制航线，显示每段距离和航向角', action='observe'), ExperimentStep(step_num=3, title='运行仿真', description='开始仿真，观察无人机沿多航段飞行', action='run_sim'), ExperimentStep(step_num=4, title='分析航段', description='查看每个航段的距离、航向角数据', action='observe')]),
        ExperimentDefinition(exp_id=4, title='顺风与逆风对比', difficulty='进阶', objective='对比无风、顺风、逆风三种情况下地速的变化，理解风对飞行速度的影响。', knowledge_tags=['顺风', '逆风', '地速', '空速'], params={'waypoints': [{'type': 'takeoff', 'east': 0, 'north': 0}, {'type': 'landing', 'east': 0, 'north': 300}], 'airspeed': 10, 'mode': 'heading_hold', 'wind_scenarios': [{'name': '无风', 'wind_direction': 0, 'wind_speed': 0}, {'name': '顺风(南风)', 'wind_direction': 180, 'wind_speed': 5}, {'name': '逆风(北风)', 'wind_direction': 0, 'wind_speed': 5}], 'wind_direction': 0, 'wind_speed': 0}, steps=[ExperimentStep(step_num=1, title='无风测试', description='设置风速=0，运行仿真，记录地速', action='run_sim'), ExperimentStep(step_num=2, title='顺风测试', description='设置南风 180°、风速 5m/s，运行仿真，对比地速', action='run_sim'), ExperimentStep(step_num=3, title='逆风测试', description='设置北风 0°、风速 5m/s，运行仿真，对比地速', action='run_sim'), ExperimentStep(step_num=4, title='总结', description='顺风时地速>空速，逆风时地速<空速', action='observe')]),
        ExperimentDefinition(exp_id=5, title='侧风导致航迹偏移', difficulty='进阶', objective='观察侧风情况下航向保持模式的实际轨迹偏移，理解航向与航迹的区别。', knowledge_tags=['侧风', '航向保持', '航迹偏移', 'Heading', 'Track'], params={'waypoints': [{'type': 'takeoff', 'east': 0, 'north': 0}, {'type': 'landing', 'east': 0, 'north': 400}], 'wind_direction': 90, 'wind_speed': 5, 'airspeed': 10, 'mode': 'heading_hold'}, steps=[ExperimentStep(step_num=1, title='加载场景', description='向北飞行，东风 90° 侧吹', action='set_param'), ExperimentStep(step_num=2, title='运行仿真', description='以航向保持模式运行仿真', action='run_sim'), ExperimentStep(step_num=3, title='观察偏移', description='对比规划航迹（蓝色虚线）与实际轨迹（橙色实线）', action='observe'), ExperimentStep(step_num=4, title='分析原因', description='东风从右侧吹来，将飞机推向左（西）侧', action='observe'), ExperimentStep(step_num=5, title='查看数据', description='记录航向 0° vs 航迹约 338° 的差值', action='observe')]),
        ExperimentDefinition(exp_id=6, title='航向保持模式分析', difficulty='进阶', objective='深入理解航向保持模式下 Heading、Track、Drift Angle 三者关系。', knowledge_tags=['航向保持', 'Heading', 'Track', 'Drift'], params={'waypoints': [{'type': 'takeoff', 'east': 0, 'north': 0}, {'type': 'waypoint', 'east': 200, 'north': 200}, {'type': 'landing', 'east': 400, 'north': 200}], 'wind_direction': 135, 'wind_speed': 4, 'airspeed': 10, 'mode': 'heading_hold'}, steps=[ExperimentStep(step_num=1, title='加载任务', description='加载多航段任务，设置东南风', action='set_param'), ExperimentStep(step_num=2, title='运行仿真', description='运行仿真，观察飞行状态面板', action='run_sim'), ExperimentStep(step_num=3, title='观察差异', description='注意航向（黄色箭头）与航迹（绿色线）的差异', action='observe'), ExperimentStep(step_num=4, title='记录数据', description='记录每个航段的 Heading、Track、Drift Angle', action='observe')]),
        ExperimentDefinition(exp_id=7, title='航迹保持与偏流修正', difficulty='进阶', objective='理解航迹保持模式下飞机如何自动修正航向以保持预定航线。', knowledge_tags=['航迹保持', '偏流修正', 'Track Hold', 'Drift'], params={'waypoints': [{'type': 'takeoff', 'east': 0, 'north': 0}, {'type': 'landing', 'east': 0, 'north': 400}], 'wind_direction': 90, 'wind_speed': 5, 'airspeed': 10, 'mode': 'track_hold'}, steps=[ExperimentStep(step_num=1, title='加载场景', description='向北飞行，东风侧吹，选择航迹保持模式', action='set_param'), ExperimentStep(step_num=2, title='运行仿真', description='运行仿真观察修正效果', action='run_sim'), ExperimentStep(step_num=3, title='观察修正', description='注意飞机机头偏向右（上风方向）', action='observe'), ExperimentStep(step_num=4, title='对比分析', description='与实验5（航向保持）对比偏移量', action='observe'), ExperimentStep(step_num=5, title='查看修正角', description='在状态面板查看修正航向和偏流角', action='observe')]),
        ExperimentDefinition(exp_id=8, title='综合航点任务', difficulty='综合', objective='综合运用航向角、航迹角、偏流修正等知识完成复杂航点任务。', knowledge_tags=['综合', '航向角', '航迹', '偏流', '距离'], params={'waypoints': [{'type': 'takeoff', 'east': 0, 'north': 0}, {'type': 'waypoint', 'east': 150, 'north': 100}, {'type': 'waypoint', 'east': 300, 'north': 50}, {'type': 'waypoint', 'east': 250, 'north': 300}, {'type': 'waypoint', 'east': 100, 'north': 250}, {'type': 'landing', 'east': 350, 'north': 400}], 'wind_direction': 225, 'wind_speed': 3, 'airspeed': 12, 'mode': 'track_hold'}, steps=[ExperimentStep(step_num=1, title='加载综合任务', description='加载包含 5 个航段 + 西南风的综合任务', action='set_param'), ExperimentStep(step_num=2, title='运行仿真', description='以航迹保持模式运行完整仿真', action='run_sim'), ExperimentStep(step_num=3, title='观察各航段', description='注意每个航段航向与航迹的差异', action='observe'), ExperimentStep(step_num=4, title='分析结果', description='汇总总距离、总时间、最大偏流角等数据', action='observe')])
    ]

EXPERIMENTS = _build_experiments()

def get_all_experiments():
    return EXPERIMENTS

def get_experiment(exp_id):
    return next((e for e in EXPERIMENTS if e.exp_id == exp_id), None)
