"""Main-window simulation refresh reconstructed from release bytecode."""
from .map_scene import en_to_scene


class MainSimulationTickMixin:
    def _sim_tick(self):
        if not self._simulator or not self._simulator.running:
            return
        steps = max(1, int(self._sim_speed))
        for _ in range(steps):
            if not self._simulator.running:
                break
            self._simulator.step()
        ac = self._aircraft
        pos = en_to_scene(ac.position_east, ac.position_north)
        self.aircraft_item.setPos(pos)
        self.aircraft_item.set_angles(ac.heading, ac.track_angle)
        self.map_scene.draw_actual_track(self._simulator.trajectory)
        if self._wind_speed > 0.01:
            self.map_scene.draw_velocity_vectors(ac.position_east, ac.position_north,
                ac.airspeed, ac.heading, self._wind_direction, self._wind_speed,
                ac.speed_east, ac.speed_north)
        self.sidebar.flight_status.update_state(ac.state_dict())
        self.sidebar.flight_status.update_time(self._simulator.elapsed_time, self._simulator.finished)
        self.sidebar.flight_status.update_target(self._simulator.current_wp_index + 1, len(self._mission))
        if self._simulator.finished:
            self._sim_timer.stop()
            self._sim_running = False
            self.flight_control.set_running_state(False, finished=True)
            self._exp_page.set_simulator(self._simulator)
