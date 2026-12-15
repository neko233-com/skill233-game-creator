# Game Creator · 多 Agent 游戏制作 Skill

主 Agent 负责目标、排序、审美和集成，子 Agent 并行做玩法、数值、视听、程序与独立验收。支持 **2D、2.5D 和 3D**。游戏默认单机，按项目选横屏或竖屏一种游玩方向。只有明确要求时才启用联网或双向游玩。

**[进入 Skill](skills/game-creator/SKILL.md)** · [制作计划模板](skills/game-creator/assets/production-plan.md) · [《灯塔邮差》案例](skills/game-creator/references/lighthouse.md) · [自动化测试](tests/test_skill.py)

[长篇叙事与技术美术](skills/game-creator/references/branch-performance.md) 包含分支路径核验、逐字演出、可拖动时间轴、2D 光照、拟物卡片与后处理验收。可用 [route_check.py](skills/game-creator/scripts/route_check.py) 检查展开后的状态图、死路、不可达节点与最短有效时长。

## 可玩项目与框架参考

[《绯云录》Web 2.5D 游戏](https://github.com/neko233-com/skill233-game-demo) 在独立公开仓库。它用 Three.js、TypeScript 和 WebSocket 实现三波战斗、引导、技能前后摇、升级与结算。安装本 Skill 或克隆本仓库都不会下载游戏源码、素材与依赖。

- [按引擎选框架](skills/game-creator/references/frameworks.md)　Godot、Unity、Cocos Creator、Unreal 的时钟、输入、网络和测试接入。
- [Web 方案](skills/game-creator/references/web-frameworks.md)　分别对照 PixelJS、PixiJS、Phaser、Three.js、Babylon.js 与 Canvas 2D，按渲染需求和项目版本选择。
- [战斗工程](skills/game-creator/references/combat-runtime.md)　MVC 边界、ECS 系统顺序、固定 Tick、命令缓存、快照、权威同步和回放验证。
- [验收模板](skills/game-creator/assets/acceptance.md)　开发期间只跑改动相关的局部检查，所有约定功能接入后再做完整回归和视觉验收。

维护指南时按引擎与版本记录实测差异。当前三维 Web 案例实际运行的是 Three.js；其他方案提供选型、文档入口和局部验证方法。

## 本地存档、事件和可复用代码

- [本地存储](skills/game-creator/references/persistence.md)　区分偏好、永久进度、局内检查点和缓存，处理多槽、版本迁移、损坏与写入失败。
- [Event 事件系统](skills/game-creator/references/events.md)　规则提交后再分发，按作用域管理订阅、去重、回放与可靠副作用。
- [复用与迁移](skills/game-creator/references/reuse.md)　禁止魔法值和散落硬编码。用第二套内容、替代后端及无界面回放验证边界。

**直接运行**　在仓库根目录使用 Python 3.9+，为 [断点实验](skills/game-creator/references/checkpoint.md) 选择独立临时数据库。下面三条命令分别点灯、重启恢复、重传。最后仍有一格油，只有首次发出点灯事件。

```sh
python skills/game-creator/scripts/checkpoint.py skills/game-creator/assets/lighthouse.json direct 1 q1 --slot pilot --db trial.sqlite
python skills/game-creator/scripts/checkpoint.py skills/game-creator/assets/lighthouse.json direct --slot pilot --db trial.sqlite
python skills/game-creator/scripts/checkpoint.py skills/game-creator/assets/lighthouse.json direct 1 q1 --slot pilot --db trial.sqlite
```

**审查已有项目**　`$game-creator 追踪一次领取奖励，从配置、规则提交、事件到本地存档。修复重复发奖和读档覆盖，换一套奖励数据及存储实现，给我重开验证和可迁移范围。`

## PC、移动端与全平台适配

[Device Adaptation · 独立设备适配 Skill](skills/device-adaptation/SKILL.md) 可单装。处理方向、安全区、折叠屏、分屏、输入与暂停恢复。用 [横屏](skills/device-adaptation/assets/landscape.json) 和 [竖屏](skills/device-adaptation/assets/portrait.json) 两份独立样本检查 18 种窗口条件，按项目替换阈值。规划器报告选中的安全窗格或需提示的原因，实际交互和可读性另做视觉验收。

```sh
python skills/device-adaptation/scripts/plan.py skills/device-adaptation/assets/landscape.json skills/device-adaptation/assets/portrait.json
```

| 目标 | 建议从这里开始 |
|---|---|
| [PC 桌面](skills/game-creator/references/desktop.md) | 窗口、跨屏 DPI、超宽屏、键鼠与手柄、画质、构建和用户数据 |
| [移动端](skills/game-creator/references/mobile.md) | 刘海、折叠和分屏、软键盘、多指触控、切后台、温控与资源 |
| [全平台与移植](skills/game-creator/references/cross-platform.md) | 共用规则和端侧能力、账号与存档、跨端兼容、平台交付与验收范围 |
| [各引擎 UI](skills/game-creator/references/ui-engines.md) | Godot、Unity、Cocos Creator、Unreal 和 Web 的布局、焦点、命中与验证 |
| [适配问题排查](skills/game-creator/references/adaptation.md) | 从故障现象找复现步骤，导出实测布局检查截字、遮挡和热区冲突 |

**直接试排**　下载后用浏览器打开 [ui-lab.html](skills/game-creator/assets/ui-lab.html)，无需安装依赖。试着把宽度调到 240 px、文字放大到 200%，切换德语或阿拉伯语，连续点 +5、+2、−10，观察 [排版与对齐](skills/game-creator/references/adaptive-text.md) 和 [文字变动高亮](skills/game-creator/references/text-motion.md)。[四套提示色](skills/game-creator/references/palette.md) 都能按用户美术风格改色并导出 JSON。

**检查实际界面**　按 [输入示例](skills/game-creator/references/adaptation.md#布局检查输入) 保存引擎输出，在仓库根目录运行 `python skills/game-creator/scripts/layout_check.py frame.json`。报告列出控件 ID、越界方向和距离、互相遮挡的热区。浏览器试排与矩形检查都需要配合目标构建的视觉和操作验证。

## 安装

两个 Skill 均能独立使用。将 [game-creator](skills/game-creator) 或 [device-adaptation](skills/device-adaptation) 整个目录复制到宿主的技能目录，保留内部结构。以 Codex 为例，可以直接使用以下请求。

> 请使用 $skill-installer 从 https://github.com/neko233-com/skill233-game-creator/tree/main/skills/game-creator 安装 game-creator。

> 请使用 $skill-installer 从 https://github.com/neko233-com/skill233-game-creator/tree/main/skills/device-adaptation 安装 device-adaptation。

也可以通过 GitHub CLI 克隆仓库后手动安装。PowerShell 示例使用默认用户目录，已安装同名 Skill 时会停止覆盖。

```powershell
gh repo clone neko233-com/skill233-game-creator
Set-Location skill233-game-creator
$homeDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$target = Join-Path $homeDir 'skills/game-creator'
if (Test-Path -LiteralPath $target) { throw "已有同名 Skill，请先核对版本" }
New-Item -ItemType Directory -Force -Path (Split-Path $target) | Out-Null
Copy-Item -LiteralPath skills/game-creator -Destination $target -Recurse
```

重启 Codex 后用 `$game-creator` 调用。可用的子 Agent 数、引擎、资产生成与设备测试能力取决于宿主环境。不能并行时按相同分工串行推进。阅读指南无需 Python，配表实验和画布预检用 Python 3.9+ 标准库。

## 空间、平台与手感

| 选择 | 工作流如何落地 |
|---|---|
| [2D](skills/game-creator/references/dimensions.md#2d-路径) | 横版、俯视与等距地图，精灵排序、二维碰撞、像素缩放与拾取 |
| [2.5D](skills/game-creator/references/dimensions.md#25d-路径) | **底层使用真实 3D 场景**，按玩法约束相机、移动平面或轨道，处理深度、光照、遮挡和交互 |
| [3D](skills/game-creator/references/dimensions.md#3d-路径) | 第一或第三人称、自由视角、高差与寻路、镜头避障和根运动 |
| [目标平台与方向](skills/game-creator/references/platforms.md) | 手机、平板、桌面、Web、小游戏、主机与掌机等。按握姿、安全区、输入和性能预算规划横屏、竖屏或双向布局 |
| [打击感与操作反馈](skills/game-creator/references/impact.md) | 轻重、多段、落空、闪避、防御、暴击、免疫、受击，以及移动、采集、建造、解谜和界面反馈 |

## 直接试试

**折叠屏**　`$device-adaptation 这款游戏只横屏游玩。比较书本姿态、上下双屏和连续内屏，验证全屏时旋转暂停、右窗格命中、按住技能被中断和恢复。`

**艺术验收**　`$game-creator 用现有母版统一动作图标、文案和配色，比较两种镜头节奏与配器，验收低画质下的预警 Shader、静音与减弱运镜。给我可安装包与同条件性能对照。`

[艺术把关](skills/game-creator/references/art-review.md) · [运镜和震动](skills/game-creator/references/camera.md) · [Shader](skills/game-creator/references/shaders.md) · [音乐与混音](skills/game-creator/references/music.md) · [性能剖析](skills/game-creator/references/performance.md) · [打包与回滚](skills/game-creator/references/packaging.md)

**整项目**　`$game-creator 用 Godot 4 做一款俯视角夜航送信游戏。请派子 Agent 并行做关卡、美术和独立 QA。先实现能投递、失败后可恢复的第一关，给我运行入口和测试结果。`

**跨屏适配**　`$game-creator 用 Unity 做 2.5D 平台跳跃，角色在 3D 场景里沿固定平面移动。首发 Android 竖屏，兼容 PC 横屏。让关卡和 UI 子 Agent 分别检查预警距离与拇指遮挡，再用同一关复测。`

**全平台**　`$game-creator 为现有游戏规划 PC、手机、掌机和 Web 发行。安排子 Agent 分别验证低配手机触控、宽屏键鼠和手柄焦点。用同一关比较引导、结算、存档和异常恢复，列明已测设备和缺口。`

**界面适配**　`$game-creator 保留现有水墨母版，给出三套提示色搭配。修复结算页长译文挤掉按钮的问题，让数值变化局部高亮，复验大字号、横竖屏切换和减少动效。`

**手感**　`$game-creator 调整 3D 动作游戏的轻击、重击、多段、落空和破防。给出可以对照测试的停顿、受击姿势、镜头、音效与触觉参数，验证关闭震屏后仍能分辨结果。`

**策划**　`$game-creator 只出设计稿。为一款每局 6 分钟的经营游戏排 5 分钟、30 分钟、第一天、第二天和第七天进度。推算资源缺口，并说明砍掉一半工期时保留什么。`

**视听**　`$game-creator 根据项目里的角色母版，设计三个雨天造型。统一比例、道具左右和颜色，给出 64 像素辨识检查、Spine 拆件和点灯特效时序。`

**调试**　`$game-creator 检查现有 Unity 项目里连按技能重复扣费的问题。保留原始配置，让 QA 独立复现，修复后给我同一用例的前后结果。`

**Web 移植**　`$game-creator 将现有玩法移到手机浏览器。复用规则与测试数据，重点验证触摸、暂停恢复、音频解锁、存档和低端设备表现。`

## 工作分工

| 工作 | 可直接使用的指南 |
|---|---|
| 制作人 / PM | [立项、目标和优先级、任务单、子 Agent 文件分工与合流](skills/game-creator/references/production.md) |
| 玩法与内容 | [核心循环与关卡](skills/game-creator/references/gameplay.md) · [世界观与分支剧情](skills/game-creator/references/narrative.md) · [玩家流程](skills/game-creator/references/progression.md) · [新手引导](skills/game-creator/references/onboarding.md) |
| 系统策划 | [经济数值](skills/game-creator/references/balance.md) · [业务配置](skills/game-creator/references/config.md) · [技能编辑](skills/game-creator/references/abilities.md) |
| 美术与动效 | [角色原画与风格一致性](skills/game-creator/references/art-direction.md) · [场景与技术美术](skills/game-creator/references/environment.md) · [帧动画与 Spine](skills/game-creator/references/animation-2d.md) · [3D 动画](skills/game-creator/references/animation-3d.md) · [特效与音频](skills/game-creator/references/vfx-audio.md) |
| 研发 | [共用规则、存档与移植](skills/game-creator/references/engineering.md) · [Godot](skills/game-creator/references/godot.md) · [Unity](skills/game-creator/references/unity.md) · [Web](skills/game-creator/references/web.md) · [AI、程序化内容与多人社交](skills/game-creator/references/online-ai.md) |
| 体验、质量与发行 | [UX、无障碍与本地化](skills/game-creator/references/ux.md) · [QA](skills/game-creator/references/qa.md) · [玩家研究与量化](skills/game-creator/references/research.md) · [商业评估与发行运营](skills/game-creator/references/release.md) |

## 检查横竖屏裁切

这条命令检查 1600×900 设计稿在两种屏幕居中铺满时，右侧路标能否完整显示。第二个视口上下各留 60 单位安全边距。参数使用同一套视口单位。

```sh
python skills/game-creator/scripts/viewport.py --design 1600x900 --mode cover --view 1920x1080 --view 900x1600@0,60,0,60 --protect 1200,350,160,120
```

横屏通过，竖屏右侧越界，预期退出码为 1。把保护框移到 `720,350,160,120` 再跑，两端都通过。此工具检查居中等比画布和正交平面，透视相机与真实触控另做实机验证。详见 [四种缩放策略与输入映射](skills/game-creator/references/platforms.md)。

## 跑一轮数值实验

在仓库根目录运行。直行更快，绕路能补一格油。试着把点亮一座航标的成本从 1 格改到 2 格。

```sh
python skills/game-creator/scripts/game_config.py check skills/game-creator/assets/lighthouse.json
python skills/game-creator/scripts/game_config.py edit skills/game-creator/assets/lighthouse.json light_beacon --cost 2 --out candidate.json
```

| 路线 | 原配置 | 候选配置 |
|---|---|---|
| 带 2 格直行 | 两盏都亮 | 第二盏缺油 |
| 带 1 格直行 | 第二盏缺油 | 第一盏就缺油 |
| 带 1 格绕路补给 | 两盏都亮 | 第二盏缺油 |

第二条命令会创建新文件并返回退出码 1，表示发现行为变化。[查看如何调整和复测](skills/game-creator/references/lighthouse.md)。工具只推演给定步骤，实际引擎集成与真人体验需要分别验证。

在仓库根目录执行 `python -m unittest discover -s tests -v` 运行测试。欢迎用可复现的输入、实际行为和期望结果报告问题。

## 设计参考

工作流参考 [《如何打造一款好游戏 · 量化手册》](https://designer.poko.top/) 中的 [原型验证](https://designer.poko.top/#/dev/prototype)、[跨模块协作](https://designer.poko.top/#/studio/collab)、[双轨评测](https://designer.poko.top/#/feel/scales) 和 [校准边界](https://designer.poko.top/#/theory/limits) 等章节。《灯塔邮差》是本仓库的原创联调案例。示例时长、成本和验收条件供项目校准，不代表行业基准。
