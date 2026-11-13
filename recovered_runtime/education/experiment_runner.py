"""
将教学实验参数转换为任务航线与仿真配置。




"""
 
from typing import List, Dict, Any, Optional
from core.coordinate import Waypoint, WaypointType
from core.mission import Mission
from education.experiments import ExperimentDefinition, get_experiment
 
 
def experiment_to_mission(exp: ExperimentDefinition) -> Mission:
    """
    将实验参数转换为 Mission 对象
 
    输入约定：
        exp: 实验定义
 
    输出：
        Mission 对象，包含实验中定义的所有航点
    """
    mission = Mission(exp.title)
 
    wp_params = exp.params.get("waypoints", [])
    for i, wp_data in enumerate(wp_params):
        type_map = {
            "takeoff": WaypointType.TAKEOFF,
            "waypoint": WaypointType.WAYPOINT,
            "landing": WaypointType.LANDING,
        }
        wp_type = type_map.get(wp_data["type"], WaypointType.WAYPOINT)
        wp = Waypoint(
            id=i,
            type=wp_type,
            east=wp_data["east"],
            north=wp_data["north"],
        )
        mission.add_waypoint(wp)
 
    return mission
 
 
def experiment_to_config(exp: ExperimentDefinition) -> Dict[str, Any]:
    """
    读取实验运行所需的飞行与风场参数。
 
    输出：
        {
            "mission": Mission,
            "wind_direction": float,
            "wind_speed": float,
            "airspeed": float,
            "mode": "heading_hold" | "track_hold",
        }
    """
    return {
        "mission": experiment_to_mission(exp),
        "wind_direction": exp.params.get("wind_direction", 0),
        "wind_speed": exp.params.get("wind_speed", 0),
        "airspeed": exp.params.get("airspeed", 10),
        "mode": exp.params.get("mode", "heading_hold"),
    }
 
 
def load_experiment_by_id(exp_id: int) -> Optional[Dict[str, Any]]:
    """
    根据实验 ID 加载实验配置
 
    输入约定：
        exp_id: 实验编号 (1-8)
 
    输出：
        配置字典，或 None
    """
    exp = get_experiment(exp_id)
    if exp is None:
        return None
    return experiment_to_config(exp)
