# 考试重考 Implementation Plan

> **For agentic workers:** Execute inline; use test-driven development and check each item. Git operations are batched after the stage, per user request.

**Goal:** 考试成绩页提供重新考试入口，并保证考试记录与计时互不干扰。

**Architecture:** `ExamPage` 控制配置、答题和成绩三个状态；重新考试按钮切回配置，开始考试初始化新的 `Exam` 和计时器；已评分的考试拒绝重复提交。

**Tech Stack:** Python 3.13、PySide6、SQLite、pytest。

## Global Constraints

- 不修改题库或数据库结构；历史记录必须保留。
- 测试使用独立临时数据目录；完成阶段后才提交与推送。

### Task 1: 考试复用与重复提交

**Files:** Modify `recovered_runtime/ui/learning_pages.py`; test `tests/test_exam_retry_workflow.py`; adjust bytecode parity exclusions in `tests/test_learning_pages_source.py`.

**Interfaces:** `ExamPage.btn_retry_exam` is a `QPushButton`; `ExamPage._return_to_exam_config()` switches from results to configuration; `_start_exam()` initializes independent answers and timer; `_submit_exam()` is idempotent per exam.

- [x] Write an offscreen Qt integration test that starts a timed exam, submits twice, verifies one record, clicks `btn_retry_exam`, starts an untimed exam and verifies a clean answer list, timer state and preserved history.
- [x] Run `python -m pytest tests/test_exam_retry_workflow.py -q`; confirm it fails because the initial countdown label was not set.
- [x] Add the result button and `_return_to_exam_config`; initialize timer label at exam start and return immediately from `_submit_exam` if `_graded` is true.
- [x] Run `python -m pytest tests/test_exam_retry_workflow.py tests/test_exam_unanswered.py tests/test_exam_choice_navigation.py tests/test_learning_pages_source.py -q` and require all pass.

### Task 2: 构建与回归

**Files:** Update `README.md` only when the new package succeeds; generate a new package outside existing release folders.

- [x] Run the complete `tests/` suite against the new EXE by setting `UAV_RECOVERY_EXE` to its absolute path; require no skipped package check (58 passed).
- [ ] After the whole stage is checked, commit and push the related changes together, preserving old packages.
