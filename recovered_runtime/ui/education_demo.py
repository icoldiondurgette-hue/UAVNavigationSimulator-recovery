"""Teaching interaction methods reconstructed from the released bytecode.

Not wired into the page until the remaining layout is reconstructed.
"""
from education.teaching_utils import compute_heading_demo, compute_wind_demo


class EducationDemoMixin:
    def _chapter_number(self, ch_id: str) -> str:
        order = {'heading': '1', 'track': '2', 'heading_vs_track': '3',
                 'wind_direction': '4', 'wind_effects': '5',
                 'velocity_triangle': '6', 'drift_and_correction': '7'}
        return order.get(ch_id, '?')

    def _update_heading_graphic(self):
        self.heading_arc.set_points(self.spin_e1.value(), self.spin_n1.value(),
                                    self.spin_e2.value(), self.spin_n2.value())
        self._refresh_demo_result()

    def _update_wind_graphic(self):
        self.wind_graphic.set_params(self.spin_wind_direction.value(), self.spin_wind_speed.value())
        self._refresh_demo_result()

    def _update_triangle_graphic(self):
        self.vel_triangle.set_params(self.spin_as.value(), self.spin_hd.value(),
                                     self.spin_wd.value(), self.spin_ws.value())
        self._refresh_demo_result()

    def _update_heading_track_graphic(self):
        self.hvstrack.set_params(self.spin_hvt_heading.value(), self.spin_hvt_track.value(),
                                 self.spin_hvt_wind.value(), self.spin_hvt_speed.value())
        self._refresh_demo_result()

    def _refresh_demo_result(self):
        if not hasattr(self, 'lbl_demo_result'):
            return
        index = self.graphics_stack.currentIndex()
        if index == 0:
            demo = compute_heading_demo(self.spin_e1.value(), self.spin_n1.value(),
                                        self.spin_e2.value(), self.spin_n2.value())
            self.lbl_demo_result.setText(f"实时结果：航向角 {demo['heading']:.1f}°\nΔE={demo['de']:.1f}，ΔN={demo['dn']:.1f}")
        elif index == 1:
            demo = compute_wind_demo(self.spin_wind_direction.value(), self.spin_wind_speed.value())
            self.lbl_demo_result.setText(f"实时结果：{demo['wind_name']}，吹向 {demo['blow_to']:.0f}°")
        elif index == 2:
            from education.teaching_utils import compute_velocity_triangle_demo
            demo = compute_velocity_triangle_demo(self.spin_as.value(), self.spin_hd.value(),
                                                  self.spin_wd.value(), self.spin_ws.value())
            self.lbl_demo_result.setText(f"实时结果：地速 {demo['ground_speed']:.1f} m/s，偏流 {demo['drift_angle']:+.1f}°")
        else:
            drift = (self.spin_hvt_track.value() - self.spin_hvt_heading.value() + 180) % 360 - 180
            self.lbl_demo_result.setText(f'实时结果：航向/航迹差 {drift:+.1f}°')
