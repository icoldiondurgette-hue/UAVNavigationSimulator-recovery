"""Experiment step controller reconstructed from released bytecode.

Not yet wired into the application while the page is being reconstructed.
"""
from education.experiments import get_experiment
from education.experiment_runner import load_experiment_by_id
from education.teaching_utils import analyze_experiment_result


class ExperimentStepsMixin:
    def set_simulator(self, sim):
        self._simulator = sim

    def _on_start_experiment(self, exp_id):
        self._current_exp_id = exp_id
        self._current_step = 0
        exp = get_experiment(exp_id)
        if exp is None:
            return
        self.lbl_exp_title.setText(f'实验{exp.exp_id}: {exp.title}')
        self.lbl_objective.setText(f'目标: {exp.objective}')
        self.progress.setMaximum(len(exp.steps))
        self.result_browser.setVisible(False)
        self._update_step_display()
        self._stack.setCurrentIndex(1)

    def _go_to_list(self):
        self._stack.setCurrentIndex(0)

    def _prev_step(self):
        if self._current_step > 0:
            self._current_step -= 1
            self._update_step_display()

    def _next_step(self):
        exp = get_experiment(self._current_exp_id)
        if exp and self._current_step < len(exp.steps) - 1:
            self._current_step += 1
            self._update_step_display()

    def _update_step_display(self):
        exp = get_experiment(self._current_exp_id)
        if exp is None:
            return
        self.progress.setValue(self._current_step + 1)
        if self._current_step < len(exp.steps):
            step = exp.steps[self._current_step]
            self.lbl_step.setText(f'步骤 {step.step_num}/{len(exp.steps)}')
            self.lbl_step_desc.setText(f'<b>{step.title}</b><br><br>{step.description}')
            if step.action == 'run_sim':
                self.btn_action.setText('▶ 运行仿真')
            elif step.action == 'set_param':
                self.btn_action.setText('📋 加载参数')
            else:
                self.btn_action.setText('✓ 完成观察')

    def _on_action_clicked(self):
        exp = get_experiment(self._current_exp_id)
        if exp is None:
            return
        step = exp.steps[self._current_step] if self._current_step < len(exp.steps) else None
        if step.action in ('set_param', 'run_sim'):
            config = load_experiment_by_id(self._current_exp_id)
            if config:
                self.experiment_load_requested.emit(config)
                self.lbl_step_desc.setText(self.lbl_step_desc.text() +
                    "<br><br><span style='color:#88cc88;'>✓ 实验参数已加载</span>")
        elif step.action == 'observe':
            if self._simulator and self._simulator.finished:
                analysis = analyze_experiment_result(self._simulator)
                self.result_browser.setVisible(True)
                self.result_browser.setHtml('<h4>📊 实验结果分析</h4><pre>' +
                                            analysis.get('summary', '暂无数据') + '</pre>')
