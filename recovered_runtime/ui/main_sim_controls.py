"""Simulation controls reconstructed from released main-window bytecode."""
from PySide6.QtWidgets import QMessageBox
from simulation.flight_mode import FlightMode
from simulation.simulator import Simulator


class MainSimulationControlsMixin:
    def _apply_wind_config(self, wd, ws, airspeed, mode):
        self._wind_direction = wd
        self._wind_speed = ws
        self._aircraft.airspeed = airspeed
        self._aircraft.mode = FlightMode(mode)
        self.flight_control.spin_wind_dir.setValue(wd)
        self.flight_control.spin_wind_speed.setValue(ws)
        self.flight_control.cmb_mode.setCurrentIndex(0 if mode == 'heading_hold' else 1)

    def _on_start_sim(self):
        if len(self._mission) < 2:
            QMessageBox.warning(self, '提示', '请至少添加 2 个航点')
            return
        if self._sim_timer.isActive():
            self._sim_timer.stop()
        self._aircraft.mode = FlightMode('heading_hold' if self.flight_control.cmb_mode.currentIndex() == 0 else 'track_hold')
        self._simulator = Simulator(self._mission.waypoints, self._aircraft,
                                    self._wind_direction, self._wind_speed, self.SIM_DT)
        self._simulator.start()
        self.aircraft_item.setVisible(True)
        self.map_scene.draw_planned_track([(wp.east, wp.north) for wp in self._mission.waypoints])
        self._sim_running = True
        self._sim_timer.start(self.TIMER_INTERVAL)
        self.flight_control.set_running_state(True)
        self._exp_page.set_simulator(self._simulator)

    def _on_pause_sim(self):
        self._sim_timer.stop()
        if self._simulator:
            self._simulator.pause()
        self._sim_running = False
        self.flight_control.set_running_state(False)

    def _on_resume_sim(self):
        if self._simulator and not self._simulator.finished:
            self._sim_timer.start(self.TIMER_INTERVAL)
            self._simulator.resume()
            self._sim_running = True
            self.flight_control.set_running_state(True)

    def _on_reset_sim(self):
        self._sim_timer.stop()
        self._sim_running = False
        self.aircraft_item.setVisible(False)
        if self._simulator:
            self._simulator.reset()
        self.map_scene.clear_all_tracks()
        self.sidebar.flight_status.clear()
        self.flight_control.set_running_state(False)

    def _on_speed_changed(self, s):
        self._sim_speed = s

    def _on_sim_mode_changed(self, m):
        self._aircraft.mode = FlightMode(m)

    def _on_wind_changed(self, d, s):
        self._wind_direction = d
        self._wind_speed = s
