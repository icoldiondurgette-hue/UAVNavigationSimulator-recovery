"""
教学章节数据结构

定义 7 个知识章节的元数据（ID、标题、标签、描述等）。
实际教学内容在 lesson_content.py 中。

本文件从发布包字节码重建，不是原始源码的逐字副本。
"""
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class LessonSection:
    """章节子节"""
    title: str
    content: str; formula: str = ""
    tip: str = ""
    example: str = ""

@dataclass
class LessonChapter:
    """知识章节"""
    id: str
    title: str; subtitle: str = ""
    tags: List[str] = field(default_factory=list)
    difficulty: str = "基础"
    tooltip: str = ""
    sections: List[LessonSection] = field(default_factory=list)

CHAPTERS: List[LessonChapter] = []
def _build_chapters() -> List[LessonChapter]:
    from .lesson_content import CH1_SECTIONS, CH2_SECTIONS, CH3_SECTIONS, CH4_SECTIONS, CH5_SECTIONS, CH6_SECTIONS, CH7_SECTIONS
    return [LessonChapter(id="heading", title="第1章：航向角 Heading", subtitle="航空标准航向角定义与计算", tags=["航向角", "Heading", "atan2", "角度系统"], difficulty="基础", tooltip="无人机机头方向与正北方向的顺时针夹角", sections=CH1_SECTIONS), LessonChapter(id="track", title="第2章：航迹角 Track", subtitle="无人机相对地面的实际运动方向", tags=["航迹角", "Track", "地速方向"], difficulty="基础", tooltip="无人机相对地面实际运动方向与正北方向的顺时针夹角", sections=CH2_SECTIONS), LessonChapter(id="heading_vs_track", title="第3章：航向与航迹区别", subtitle="理解机头方向 ≠ 实际飞行方向", tags=["航向", "航迹", "区别", "侧风"], difficulty="基础", sections=CH3_SECTIONS), LessonChapter(id="wind_direction", title="第4章：风向定义", subtitle="气象学风向约定与表示", tags=["风向", "气象学", "来向"], difficulty="基础", tooltip="气象学风向，表示风从哪里吹来", sections=CH4_SECTIONS), LessonChapter(id="wind_effects", title="第5章：顺风/逆风/侧风", subtitle="风对飞行的影响分类", tags=["顺风", "逆风", "侧风", "尾风"], difficulty="进阶", sections=CH5_SECTIONS), LessonChapter(id="velocity_triangle", title="第6章：速度矢量与速度三角形", subtitle="空速 + 风速 = 地速", tags=["速度三角形", "空速", "风速", "地速", "矢量"], difficulty="进阶", tooltip="空速矢量 + 风速矢量 = 地速矢量", sections=CH6_SECTIONS), LessonChapter(id="drift_and_correction", title="第7章：偏流角与航迹保持", subtitle="侧风下的航向修正原理", tags=["偏流角", "航迹保持", "修正", "Drift"], difficulty="进阶", tooltip="航向与航迹之间的角度差", sections=CH7_SECTIONS)]

CHAPTERS = _build_chapters()
def get_chapter(chapter_id: str) -> Optional[LessonChapter]:
    for ch in CHAPTERS:
        if ch.id == chapter_id:
            return ch
    return None

def get_all_chapters() -> List[LessonChapter]:
    return CHAPTERS
