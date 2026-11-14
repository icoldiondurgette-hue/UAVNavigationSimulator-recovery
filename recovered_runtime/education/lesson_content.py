"""教学内容从原发布包数据重建，不是原始源码逐字副本。"""
from education.lessons import LessonSection

CH1_SECTIONS = [
    LessonSection(title='1.1 航向角定义', content='航向角（Heading）是无人机机头方向与正北方向的顺时针夹角。\n\n航空标准定义：\n• 正北 = 0°\n• 正东 = 90°\n• 正南 = 180°\n• 正西 = 270°\n\n角度方向：顺时针增加。\n角度范围：0° ~ 360°。', formula='Heading ∈ [0°, 360°)', tip='⚠️ 注意：航向角采用航空标准，不是数学坐标系角度定义！\n数学中角度从 X 轴正方向逆时针为正，而航向角从 N 轴顺时针为正。', example=''),
    LessonSection(title='1.2 航向角计算公式', content='已知起点 (E₁, N₁) 和终点 (E₂, N₂)，航向角计算公式为：\n\nΔE = E₂ - E₁\nΔN = N₂ - N₁\nθ = atan2(ΔE, ΔN)\n\n其中 atan2 自动根据 ΔE 和 ΔN 的符号判断象限。\n如果 θ < 0，则加 360° 归一化到 [0°, 360°)。', formula='θ = atan2(ΔE, ΔN),  归一化到 [0°, 360°)', tip='atan2(y, x) 中第一个参数是 ΔE（东向变化），第二个是 ΔN（北向变化）。\n不要搞反顺序！', example='例：从 (0, 0) 到 (100, 100)\nΔE=100, ΔN=100\natan2(100,100)=45°\n东北方向 = 45° ✓'),
    LessonSection(title='1.3 八个基本方向验证', content='使用以下坐标组合验证航向角计算：\n\n北 (0,0)→(0,100)：0°\n东北 (0,0)→(100,100)：45°\n东 (0,0)→(100,0)：90°\n东南 (0,0)→(100,-100)：135°\n南 (0,0)→(0,-100)：180°\n西南 (0,0)→(-100,-100)：225°\n西 (0,0)→(-100,0)：270°\n西北 (0,0)→(-100,100)：315°', formula='验证：atan2(ΔE, ΔN) 归一化 ∈ [0°, 360°)', tip='可以拖动右侧交互图中的终点位置，实时观察航向角变化。', example=''),
    LessonSection(title='1.4 计算过程演示', content='点击「查看计算过程」按钮，可以看到分步推导：\n\nStep 1：计算 ΔE = E₂ - E₁\nStep 2：计算 ΔN = N₂ - N₁\nStep 3：判断象限\n  • ΔE>0, ΔN>0 → 第一象限 (0°~90°)\n  • ΔE>0, ΔN<0 → 第二象限 (90°~180°)\n  • ΔE<0, ΔN<0 → 第三象限 (180°~270°)\n  • ΔE<0, ΔN>0 → 第四象限 (270°~360°)\nStep 4：θ = atan2(ΔE, ΔN)\nStep 5：若 θ<0，θ=θ+360°\nStep 6：输出航向角', formula='', tip='永远使用 atan2 而不是 atan，因为 atan2 自动处理象限问题。', example='')
]

CH2_SECTIONS = [
    LessonSection(title='2.1 航迹角定义', content='航迹角（Track）是无人机相对地面的实际运动方向与正北方向的顺时针夹角。\n\n航迹角代表「飞机实际往哪飞」，而不是「机头指向哪」。\n\n在无风情况下：航迹角 = 航向角。\n在有风情况下：航迹角 ≠ 航向角。', formula='Track = 地速矢量的方向角', tip='航迹角由地速矢量决定。地速 = 空速矢量 + 风速矢量。', example='例：空速 10m/s 向北，东风 5m/s（从东吹来）\n地速 ≈ 10m/s 向北 + 5m/s 向西 = 西北方向\n航向角 = 0°（机头向北），航迹角 ≈ 333°（实际向西北）'),
    LessonSection(title='2.2 航迹角计算', content='地速矢量 (gs_east, gs_north)：\n\nTrack = atan2(gs_east, gs_north)，归一化到 0°~360°', formula='gs_east = as_east + w_east\ngs_north = as_north + w_north\nTrack = normalize(atan2(gs_east, gs_north))', tip='如果无人机完全静止（地速≈0），航迹角无意义。', example=''),
    LessonSection(title='2.3 航迹角与航向角对比', content='无风时两者相等。有侧风时，航向角指向机头方向，航迹角指向实际移动方向，两者之间的差称为偏流角。', formula='偏流角 = 航迹角 - 航向角', tip='偏流角为正表示向右偏，为负表示向左偏。', example='')
]

CH3_SECTIONS = [
    LessonSection(title='3.1 核心区别', content='航向（Heading）—— 机头方向\n航迹（Track）—— 实际运动方向\n\n两者在有风时不同！\n\n无风时：Heading = Track\n有风时：Heading ≠ Track', formula='', tip='💡 记住：风是让航向和航迹不同的原因。', example=''),
    LessonSection(title='3.2 侧风案例分析', content='设定：\n• 无人机航向 = 0°（正北）\n• 空速 = 10 m/s\n• 东风（风向 90°）= 从东向西吹\n• 风速 = 4 m/s\n\n结果：\n• 空速矢量：向北 10 m/s\n• 风速矢量：向西 4 m/s\n• 地速矢量：向北 10 m/s + 向西 4 m/s ≈ 向西北\n• 航向 = 0°（机头朝北）\n• 航迹 ≈ 338.2°（实际向西北偏）', formula='Track ≈ 338.2°, Heading = 0°, 差值 = -21.8°', tip='⚠️ 东风从东来向西吹，将向北飞的飞机推向左（西）侧，航迹角变小。', example='')
]

CH4_SECTIONS = [
    LessonSection(title='4.1 气象学风向约定', content='风向（Wind Direction）表示风从哪里吹来，不是吹向哪里。\n\n这是国际通用的气象学标准定义。\n\n• 北风（0°）：从北向南吹\n• 东风（90°）：从东向西吹\n• 南风（180°）：从南向北吹\n• 西风（270°）：从西向东吹\n• 东南风（135°）：从东南向西北吹', formula='Wind direction = 风的来向', tip='❗ 注意：风向描述的是来向，不是吹去的方向。\n风速矢量（去向）= 风向 + 180°。', example=''),
    LessonSection(title='4.2 风速矢量计算', content='将风向和风速转换为二维矢量：\n\n风吹去的方向 = 风向 + 180°\nwind_east = wind_speed × sin(blow_to_deg)\nwind_north = wind_speed × cos(blow_to_deg)\n\n例如东风 90°，风速 5 m/s：\n吹向 270°（向西）\nwind_east = 5 × sin(270°) = -5 m/s\nwind_north = 5 × cos(270°) = 0 m/s', formula='V_wind = (speed × sin(wd+180°), speed × cos(wd+180°))', tip='在软件中所有风向均采用气象学标准。', example='')
]

CH5_SECTIONS = [
    LessonSection(title='5.1 风对飞行的影响分类', content='根据风相对于飞机航向的方向，分为四种情况：\n\n• 顺风（Tailwind）：风向与航向相反\n  → 地速 > 空速，飞行更快\n\n• 逆风（Headwind）：风向与航向相同\n  → 地速 < 空速，飞行更慢\n\n• 左侧风（Crosswind Left）：风从左侧吹来\n  → 航迹偏右\n\n• 右侧风（Crosswind Right）：风从右侧吹来\n  → 航迹偏左', formula='', tip='判断方法：计算风向与航向的夹角差。\n差 ≈ 0° → 逆风\n差 ≈ 180° → 顺风\n差 ≈ 90°或270° → 侧风', example=''),
    LessonSection(title='5.2 顺风示例', content='航向 0°（向北），南风 180°（从南向北吹）\n空速 10 m/s，风速 5 m/s\n地速 = 10 + 5 = 15 m/s（更快！）', formula='地速 = 空速 + 风速（顺风时）', tip='', example='顺风：地速 15 m/s > 空速 10 m/s'),
    LessonSection(title='5.3 逆风示例', content='航向 0°（向北），北风 0°（从北向南吹）\n空速 10 m/s，风速 5 m/s\n地速 = 10 - 5 = 5 m/s（更慢！）', formula='地速 = 空速 - 风速（逆风时）', tip='', example='逆风：地速 5 m/s < 空速 10 m/s')
]

CH6_SECTIONS = [
    LessonSection(title='6.1 速度矢量基本关系', content='速度三角形（Wind Triangle）是理解风对飞行影响的核心工具：\n\n空速矢量 + 风速矢量 = 地速矢量\n\n• 空速矢量：无人机相对空气的速度，方向=航向\n• 风速矢量：空气相对地面的速度，方向=风吹向\n• 地速矢量：无人机相对地面的速度，方向=航迹', formula='V_ground = V_air + V_wind', tip='速度三角形的三个边分别对应：空速、风速、地速。\n你可以拖动右侧的参数滑块，观察三角形实时变化。', example=''),
    LessonSection(title='6.2 速度三角形图示', content='在交互图形中可以看到三个彩色箭头：\n\n⚪ 白色 = 空速矢量\n🔵 青色 = 风速矢量\n🟡 黄色 = 地速矢量\n\n三者首尾相连形成速度三角形。', formula='', tip='修改风参数（风向/风速）后，三角形会立即更新。', example='')
]

CH7_SECTIONS = [
    LessonSection(title='7.1 偏流角定义', content='偏流角（Drift Angle）是航向角与航迹角之间的差值：\n\nDrift = Track - Heading\n\n• 正值：实际航迹在机头右侧（左风偏右）\n• 负值：实际航迹在机头左侧（右风偏左）\n• 无风时：Drift = 0', formula='Drift Angle = Track - Heading', tip='偏流角是由侧风引起的，顺风/逆风不会产生偏流。', example=''),
    LessonSection(title='7.2 航迹保持原理', content='航迹保持（Track Hold）模式下，无人机自动修正航向以抵消风的影响：\n\n1. 计算目标航迹角\n2. 根据风参数计算所需的偏流修正角\n3. 修正航向 = 目标航迹角 - 偏流修正角\n4. 机头偏向上风方向\n\n这样即使有侧风，实际飞行路径也能保持在预定航线上。', formula='Corrected Heading = Desired Track - Correction', tip='在航迹保持模式下，可以看到机头方向和实际运动方向不同。\n这正是教学的核心概念！', example=''),
    LessonSection(title='7.3 航向保持 vs 航迹保持', content='航向保持（Heading Hold）：\n• 机头固定指向目标\n• 实际轨迹随风偏移\n• 可能偏离预定航线\n\n航迹保持（Track Hold）：\n• 机头自动偏向上风方向\n• 实际轨迹沿预定航线\n• 需要持续计算修正角\n\n在教学实验中可以对比两种模式的效果。', formula='', tip='航迹保持更精确但需要实时计算；航向保持简单但可能偏离航线。', example='')
]

