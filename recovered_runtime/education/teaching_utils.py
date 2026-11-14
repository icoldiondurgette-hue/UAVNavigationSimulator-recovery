"""教学演示计算：从原发布包行为和字节码重建。"""


def compute_heading_demo(e1: float, n1: float, e2: float, n2: float) -> dict:
    from algorithms.heading import heading_angle
    de, dn = e2 - e1, n2 - n1
    heading = heading_angle(e1, n1, e2, n2)
    if de > 0 and dn > 0:
        quadrant = '第一象限 (0°~90°)，东北方向'
    elif de > 0 and dn < 0:
        quadrant = '第二象限 (90°~180°)，东南方向'
    elif de < 0 and dn < 0:
        quadrant = '第三象限 (180°~270°)，西南方向'
    elif de < 0 and dn > 0:
        quadrant = '第四象限 (270°~360°)，西北方向'
    elif de == 0 and dn > 0:
        quadrant = '正北方向 (0°)'
    elif de > 0 and dn == 0:
        quadrant = '正东方向 (90°)'
    elif de == 0 and dn < 0:
        quadrant = '正南方向 (180°)'
    elif de < 0 and dn == 0:
        quadrant = '正西方向 (270°)'
    else:
        quadrant = '原点（无方向）'
    return {'de': de, 'dn': dn, 'quadrant': quadrant, 'heading': heading, 'steps': [
        f'Step 1: ΔE = {e2} - {e1} = {de:.1f}',
        f'Step 2: ΔN = {n2} - {n1} = {dn:.1f}',
        f'Step 3: 判断象限 → {quadrant}',
        f'Step 4: θ = atan2({de:.1f}, {dn:.1f})',
        'Step 5: 归一化到 [0°, 360°)',
        f'Step 6: 航向角 = {heading:.1f}°']}


def compute_wind_demo(direction: float, speed: float) -> dict:
    from algorithms.wind import wind_vector
    we, wn = wind_vector(direction, speed)
    blow_to = (direction + 180) % 360
    directions = {(0, 22.5): '北风', (22.5, 67.5): '东北风', (67.5, 112.5): '东风',
                  (112.5, 157.5): '东南风', (157.5, 202.5): '南风',
                  (202.5, 247.5): '西南风', (247.5, 292.5): '西风',
                  (292.5, 337.5): '西北风', (337.5, 360): '北风'}
    wind_name = next((name for (lo, hi), name in directions.items() if lo <= direction < hi), '未知')
    return {'wind_direction': direction, 'wind_speed': speed, 'wind_name': wind_name,
            'blow_to': blow_to, 'wind_east': we, 'wind_north': wn,
            'description': f'{wind_name} {direction}°：风从{wind_name}吹来，吹向 {blow_to}°方向'}


def compute_velocity_triangle_demo(airspeed: float, heading: float, wind_dir: float, wind_speed: float) -> dict:
    from algorithms.wind import compute_ground_velocity
    return compute_ground_velocity(airspeed, heading, wind_dir, wind_speed)


def analyze_experiment_result(simulator) -> dict:
    if simulator is None:
        return {'status': 'no_data'}
    ac, traj = simulator.aircraft, simulator.trajectory
    if len(traj) < 2:
        return {'status': 'insufficient_data'}
    from algorithms.trajectory import compute_cross_track_error
    if len(simulator.waypoints) >= 2:
        wp_a, wp_b = simulator.waypoints[0], simulator.waypoints[-1]
        max_offset = max(abs(compute_cross_track_error(e, n, wp_a.east, wp_a.north,
                                                       wp_b.east, wp_b.north)) for e, n in traj)
    else:
        max_offset = 0.0
    return {'status': 'complete', 'final_position': ac.position, 'heading': ac.heading,
            'track_angle': ac.track_angle, 'drift_angle': ac.drift_angle, 'ground_speed': ac.ground_speed,
            'airspeed': ac.airspeed, 'max_cross_track_offset': max_offset,
            'total_time': simulator.elapsed_time, 'total_steps': simulator.step_count,
            'summary': (f'目标航向：{ac.heading:.1f}°\n实际航迹：{ac.track_angle:.1f}°\n'
                        f'航向-航迹差：{ac.drift_angle:+.1f}°\n最大横向偏移：{max_offset:.1f} m\n'
                        f'地速：{ac.ground_speed:.1f} m/s\n仿真时间：{simulator.elapsed_time:.1f} s')}
