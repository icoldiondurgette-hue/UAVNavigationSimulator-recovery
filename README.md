# 无人机地面站航向与航迹教学仿真系统 — 恢复工作区

## 2026-12-02 V1.0.0 最终化升级（纯源码运行与软著申请材料）

- **主窗口纯源码化**：`recovered_runtime/ui/main_window.py` 已重写为纯 Python 源码并正式接入 `main_waypoints.py`、`main_waypoint_edit.py`、`main_sim_controls.py`、`main_sim_tick.py` 四个 Mixin，同时补齐 7 个子包 `__init__.py`，运行时不再依赖 `main_window.pyc`。
- **数据库与教学功能增强**：`database/sqlite_manager.py` 全部读写入口统一使用 `contextlib.closing` 与写入异常回滚保护；`education/question_bank_data.py` 新增 6 道独立“多航点”专项题（固定题库增至 50 题）；新增「导出仿真轨迹 CSV」与「导出学习记录 CSV」。
- **测试验证**：全量回归测试 **69 passed, 2 skipped**（仅 2 项外部便携包检查按预期跳过）。
- **软著申请材料**：完整 V1.0.0 文档鉴别材料（19 页 A4 DOCX/PDF/Markdown + 16 张高清真实运行截图）及独立审计通过的 60 页 V1.0.0 源程序鉴别材料（48 个应用 `.py` 文件、7,198 行）已归档于 `docs/copyright_v1.0.0/`。

---

本仓库是恢复工作区，并非原始 V1.0.0 源码仓库。它保存历史软著源程序材料提取的 21 个文件或片段，以及从原 Portable 发布包提取的 Python 3.13 编译模块。

`recovered_fragments/_manifest.txt` 记录每个片段的原文件和行号范围。`education/experiments.py` 末尾缺失，`ui/quiz_pages.py` 从原文件第 272 行开始；这两个源码片段不能单独编译。主界面、数据库、课程、题库的完整源码及原测试、构建配置尚未恢复。

`recovered_runtime/` 内的 `.pyc` 是从原 EXE 提取的编译代码，不是可编辑源码。其旁的源码文件部分来自源码材料提取片段，其中 18 个未经功能改动的文件在 Python 3.13 下经过递归字节码结构比对（忽略可能的文档字符串）；这不能证明注释、原文件内容逐字一致。`core/command_history.py` 已针对航点重排后的撤销和重做进行修复，不再与原编译模块逐字节一致。`database/sqlite_manager.py`、`education/experiments.py`、`education/lessons.py`、`education/lesson_content.py`、`education/questions.py`、`education/question_generator.py`、`education/teaching_utils.py`、`ui/map_view.py`、`ui/aircraft_item.py` 和固定题库数据根据发布包重建，并通过部分行为对照测试；它们不是原文件逐字恢复。其余模块仍使用编译代码。该混合运行目录与原发布包的 8 个示例任务可在兼容环境下运行。历史 Git 提交记录未恢复。

仓库目前设为私有，未经权利人确认请勿公开。原软件名称和 V1.0.0 属于原项目的描述，不表示本恢复工作区达到了该版本的完整性。

航迹画布 `ui/map_scene.py` 及其轨迹、航线辅助模块均依据发布包重建并已接入；静态图元和主要航点、航线、速度矢量行为通过部分对照测试。这些文件不是原始源码逐字副本，也不代表画布的所有交互均已完成验收。

教学实验页面 `ui/experiments_page.py`、卡片 `ui/experiment_card.py` 和步骤控制 `ui/experiment_steps.py` 均根据发布包重建并已接入；“运行仿真”步骤会加载并启动仿真，“加载参数”只加载。页面布局和实验步骤通过部分对照测试，不是原始源码逐字副本。

知识教学页面 `ui/education_page.py`、交互演示控制 `ui/education_demo.py` 和课程树及章节卡片控制 `ui/education_content.py` 已根据发布包重建并接入；七章内容和交互面板通过部分对照测试，并非原始源码逐字副本。

`ui/learning_pages.py` 中的考试、错题本与学习记录类，以及 `ui/practice_methods.py` 中的部分练习答题方法来自保留的源码片段。考试切题、空答案、交卷和重考流程及错题本刷新方法已修复；练习页面的恢复实现还修复了选择残留并接入错题复习。点击错题后进入答题页面，答对才标记掌握；错题再次出现时会重新进入错题本，不修改数据库结构。练习页面布局与初始化根据发布包重建并接入；运行不再依赖 `ui/quiz_pages.pyc`，但对照测试仍需该文件。

练习首页统计与专项切换 `ui/practice_home.py` 根据发布包重建。原固定题库中“多航点”类别没有题目；当前源码在该类别无题时关联原“综合”类别的一道独立多航点题（fixed_037），不修改题库，其练习记录仍按原类别“综合”统计。该专项目前只有一道可独立使用的题目；若该题也不存在则提示并保留当前状态。

主窗口航点管理 `ui/main_waypoints.py`、属性编辑 `ui/main_waypoint_edit.py`、仿真控制 `ui/main_sim_controls.py` 和仿真刷新 `ui/main_sim_tick.py` 已单独重建并进行部分对照，但未接入。`ui/main_window.py` 是运行桥接，修正了保存已有任务时重复弹出另存为的问题；完整主窗口仍需 `ui/main_window.pyc`。

## 运行与验证

本机最近一次验收包位于同级目录 `../UAVNavigationSimulator_session_fixed/UAVNavigationSimulator_RECOVERY/`，双击其中的 `UAVNavigationSimulator_RECOVERY.exe` 启动。发送给其他人时应打包整个文件夹，不要只发送 EXE。之前的恢复包保留未覆盖。该包仍依赖随包提供的主窗口编译文件，并修复普通航线结果被误认为实验结果的问题。

同级目录另有 `UAVNavigationSimulator_RECOVERY_便携版_实验修复.zip`，可作为完整文件夹的分享副本；该压缩包不存储在此 Git 仓库中。解压后逐文件比较 SHA-256，350 个文件与上述发布目录一致，并对解压副本运行构建及隔离启动检查，5 项通过。旧的 `UAVNavigationSimulator_RECOVERY_便携版.zip` 不包含本次修复。此项验证仍在本机完成，不等于跨电脑验证。

需要匹配的 Python 3.13、PySide6 和 NumPy。当前电脑可使用：

```powershell
C:\Users\chen\.workbuddy\binaries\python\envs\uav-sim2\Scripts\python.exe recovered_runtime\main.pyc
C:\Users\chen\.workbuddy\binaries\python\envs\uav-sim2\Scripts\python.exe -m pytest tests/ -q
```

### 从仓库构建恢复包

已验证环境为 Windows 11 64 位、Python 3.13.14、PySide6 6.11.1、NumPy 2.5.2、PyInstaller 6.22.0、pytest 9.1.1。`.pyc` 编译模块需要兼容的 Python 3.13；这些版本记录的是本机实测组合，并非其他组合的兼容性承诺。

在仓库根目录、已安装上述依赖的 Python 环境中执行（`dist_rebuild` 须为新目录，避免覆盖已有包）：

```powershell
if ((Test-Path -LiteralPath 'dist_rebuild') -or (Test-Path -LiteralPath 'build_rebuild')) { throw '构建目标已存在，请先指定新的目录名。' }
$env:UAV_RECOVERY_CONSOLE = '0'
python -m PyInstaller --noconfirm --distpath dist_rebuild --workpath build_rebuild build_recovery.spec
$env:UAV_RECOVERY_EXE = (Resolve-Path 'dist_rebuild\UAVNavigationSimulator_RECOVERY\UAVNavigationSimulator_RECOVERY.exe').Path
python -m pytest tests -q
```

2026-11-15 曾从提交 `1fbde52591fa74f664f0e11d2f3bb50f482bf14c` 的临时干净本地克隆重建，并对新包执行全部恢复测试，结果为 58 项通过。GitHub `main` 当时指向同一提交；该检查没有在另一台计算机或全新安装的依赖环境中进行。

同日还对本机验收包进行了隔离启动检查：移除 Python 环境变量，将 PATH 限制为 Windows System32，并使用临时用户数据目录，程序仍能启动；加入此项后的回归为 59 项通过。这不等于在另一台未安装 Python 的机器上完成验证。

恢复测试覆盖主窗口构造、九个页面入口、航点与双模式仿真、练习答错及错题和学习记录、模拟考试、基本航向和距离计算、课程与实验数量；测试使用独立临时数据目录。这些测试不能替代原来的完整测试和 Windows 人工验收。原 Portable 发布包仍可使用，运行时须保留整个发布文件夹及 `_internal`。

实验回归覆盖 8 个实验从页面启动并通过仿真计算到达终点；主窗口的逐帧、暂停、继续与结束另由双模式航线测试覆盖。2026-11-15 在本机离屏环境使用隔离的数据目录，依次从实验页面启动 8 个实验，并对每一步调用主窗口刷新方法，8 个均到达末航点且仿真计时器停止。各实验的帧数依次为 984、727、860、299、401、562、460、793；一次性逐帧检查耗时较长，先前 180 秒的整体超时不代表实验失败。此项为源码运行环境的离屏检查，不等同于在其他电脑上对发布包进行人工操作或界面性能验收。

同日一次本机离屏定时器检查中，第 8 个实验先推进 500 步后，Qt 事件循环在约 3 秒内推进了 63 步（约 21 步/秒）；定时器设定间隔为 33 毫秒。该数据仅说明这次测试条件下的运行情况，不代表其他电脑、其他航线或实际窗口中的帧率。

`tools/recover_bytecode.py` 可以在匹配的 Python 3.13 和 PyInstaller 环境下从原 EXE 重新提取编译模块；它不会恢复源码。
