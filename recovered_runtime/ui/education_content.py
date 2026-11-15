"""Chapter navigation reconstructed from the released bytecode.

Not connected until the complete teaching page is reconstructed.
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QTreeWidgetItem, QVBoxLayout
from html import escape
from education.lessons import get_all_chapters, get_chapter

CARD_DEF = 'background:#17172f; border:1px solid #30305a; border-left:3px solid #5c91d6; padding:10px; margin:3px 0;'
CARD_FORMULA = 'background:#14281f; border:1px solid #2d6447; border-left:3px solid #65b980; padding:10px; margin:3px 0;'
CARD_EXAMPLE = 'background:#2a1e22; border:1px solid #67404b; border-left:3px solid #d38a6b; padding:10px; margin:3px 0;'
CARD_TIP = 'background:#292616; border:1px solid #6a612b; border-left:3px solid #ffdd44; padding:10px; margin:3px 0;'


class EducationContentMixin:
    def _build_tree(self):
        chapters = get_all_chapters()
        for ch in chapters:
            item = QTreeWidgetItem([ch.title])
            item.setData(0, Qt.UserRole, ch.id)
            item.setToolTip(0, ch.title)
            for sec in ch.sections:
                sub = QTreeWidgetItem([f'  {sec.title}'])
                sub.setData(0, Qt.UserRole, ch.id)
                sub.setToolTip(0, sec.title)
                item.addChild(sub)
            self.tree.addTopLevelItem(item)
        self.tree.expandAll()

    def _on_chapter_selected(self, current, previous):
        if current is None:
            return
        ch_id = current.data(0, Qt.UserRole)
        if ch_id is None:
            return
        self._current_chapter_id = ch_id
        ch = get_chapter(ch_id)
        if ch is None:
            return
        while self.card_layout.count():
            item = self.card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.card_layout.addWidget(self._make_card(
            f"<span style='color:#ffdd44;font-size:12px;'>第 {self._chapter_number(ch_id)} 章 / {ch.difficulty}"
            f"</span><br><b style='font-size:19px;color:#ffffff;'>{ch.title}"
            f"</b><br><span style='font-size:13px;color:#9da2c0;'>{ch.subtitle}</span>",
            'background:#1a1a3e; border:1px solid #454575; border-top:3px solid #ffdd44; padding:14px;'))
        concepts = [(sec.title, sec.content) for sec in ch.sections if sec.content]
        formulas = [(sec.title, sec.formula) for sec in ch.sections if sec.formula]
        examples = [(sec.title, sec.example) for sec in ch.sections if sec.example]
        tips = [(sec.title, sec.tip) for sec in ch.sections if sec.tip]
        self._add_content_group('01  核心概念', '建立本章的基础认知', concepts, CARD_DEF)
        self._add_content_group('02  计算公式', '仅展示本章实际提供的公式', formulas, CARD_FORMULA, preformatted=True)
        self._add_content_group('03  示例分析', '结合已有步骤理解计算过程', examples, CARD_EXAMPLE, preformatted=True)
        self._add_content_group('04  重点提示', '容易混淆的关键判断', tips, CARD_TIP)
        learning_points = []
        if ch.tooltip:
            learning_points.append(('本章学习要点', ch.tooltip))
        if ch.tags:
            learning_points.append(('关键词', ' · '.join(ch.tags)))
        self._add_content_group('05  本章学习要点', '完成本章后应能掌握的内容', learning_points, CARD_TIP)
        experiment_card = QFrame()
        experiment_card.setStyleSheet('background:#18213a; border:1px solid #38557d; border-left:3px solid #5f9fe7; padding:10px;')
        experiment_layout = QHBoxLayout(experiment_card)
        experiment_text = QLabel('通过交互实验验证本章知识\n在真实任务参数下观察航向、航迹与风场的关系。')
        experiment_text.setStyleSheet('color:#b6c9e7;')
        experiment_layout.addWidget(experiment_text, 1)
        self.btn_open_experiments = QPushButton('进入教学实验中心')
        self.btn_open_experiments.setStyleSheet('background:#24466f; border:1px solid #5f9fe7; color:#ffffff; padding:7px 12px;')
        self.btn_open_experiments.clicked.connect(self.experiment_requested.emit)
        experiment_layout.addWidget(self.btn_open_experiments)
        self.card_layout.addWidget(experiment_card)
        graphic_map = {'heading': 0, 'track': 3, 'heading_vs_track': 3, 'wind_direction': 1,
                       'wind_effects': 1, 'velocity_triangle': 2, 'drift_and_correction': 3}
        self.graphics_stack.setCurrentIndex(graphic_map.get(ch_id, 0))
        self.lbl_demo_context.setText(f'{ch.title}\n修改参数或拖动图形，观察本章关系的实时变化。')
        self._refresh_demo_result()
        self.card_scroll.verticalScrollBar().setValue(0)

    def _add_content_group(self, title: str, description: str, entries: list, style: str, preformatted: bool = False):
        if not entries:
            return
        group = QFrame()
        group.setStyleSheet('background:#141429; border:1px solid #303057; padding:8px;')
        layout = QVBoxLayout(group)
        layout.setContentsMargins(6, 6, 6, 6)
        label = QLabel(f"<b style='color:#d8dcef;'>{title}</b><br><span style='color:#7e84a8;font-size:11px;'>{description}</span>")
        layout.addWidget(label)
        for section_title, content in entries:
            safe_content = escape(content)
            body = safe_content.replace(chr(10), '<br>')
            if preformatted:
                body = f"<pre style='color:#e6f2e7;background:#0d0d20;padding:10px;font-size:14px;line-height:150%;'>{safe_content}</pre>"
            layout.addWidget(self._make_card(f"<b style='color:#d2d9ec;'>{escape(section_title)}</b><br><span style='color:#c4c8d8;'>{body}</span>", style))
        self.card_layout.addWidget(group)

    def _make_card(self, html: str, style: str) -> QFrame:
        card = QFrame()
        card.setStyleSheet(style)
        lbl = QLabel(html)
        lbl.setWordWrap(True)
        lbl.setTextFormat(Qt.RichText)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(lbl)
        return card
