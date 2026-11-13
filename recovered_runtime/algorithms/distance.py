"""
距离计算。
坐标使用米制 E/N 平面坐标，供航段与任务航线统计使用。


"""
 
import math
from core.coordinate import Waypoint
 
 
def euclidean_distance(wp1: Waypoint, wp2: Waypoint) -> float:
    """
    计算两个航点之间的水平航段距离，单位 m。
 
    输入约定：
        wp1: 起点航点
        wp2: 终点航点
 
    输出：
        距离（单位：米）
 
    使用示例：
        >>> a = Waypoint(0, WaypointType.WAYPOINT, 0, 0)
        >>> b = Waypoint(1, WaypointType.WAYPOINT, 3, 4)
        >>> euclidean_distance(a, b)
        5.0
    """
    de = wp2.east - wp1.east
    dn = wp2.north - wp1.north
    return math.sqrt(de * de + dn * dn)
 
 
def distance_from_coords(e1: float, n1: float, e2: float, n2: float) -> float:
    """
    计算两组 E/N 坐标的平面距离。
 
    输入约定：
        e1, n1: 起点坐标
        e2, n2: 终点坐标
 
    输出：
        距离（单位：米）
    """
    de = e2 - e1
    dn = n2 - n1
    return math.sqrt(de * de + dn * dn)
 
 
def segment_distances(waypoints: list) -> list:
    """
    按任务航点顺序返回各航段距离。
 
    输入约定：
        waypoints: 有序航点列表
 
    输出：
        每段距离列表，长度 = len(waypoints) - 1
    """
    distances = []
    for i in range(len(waypoints) - 1):
        distances.append(euclidean_distance(waypoints[i], waypoints[i + 1]))
    return distances
 
 
def total_distance(waypoints: list) -> float:
    """
    返回任务航线的总长度，单位 m。
 
    输入约定：
        waypoints: 有序航点列表
 
    输出：
        总距离（单位：米）
    """
    return sum(segment_distances(waypoints))
