# Game Creator · 多 Agent 游戏制作 Skill

让一个主 Agent 负责目标、排序和集成，让子 Agent 并行做玩法、数值、视听、程序与独立验收。可以从一张技能表开始，也可以把一个点子推进到可玩的第一关。

**[进入 Skill](skills/game-creator/SKILL.md)** · [制作计划模板](skills/game-creator/assets/production-plan.md) · [《灯塔邮差》案例](skills/game-creator/references/lighthouse.md) · [自动化测试](tests/test_skill.py)

## 安装

仓库里只有一个 Skill。将 [skills/game-creator](skills/game-creator) 整个目录复制到宿主的技能目录，保留内部结构。以 Codex 为例，可以直接使用以下请求。

> 请使用 $skill-installer 从 https://github.com/neko233-com/skill233-game-creator/tree/main/skills/game-creator 安装 game-creator。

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

重启 Codex 后用 `$game-creator` 调用。可用的子 Agent 数、引擎、资产生成与设备测试能力取决于宿主环境。不能并行时按相同分工串行推进。阅读指南无需 Python，随附的配表实验用 Python 3.9+ 标准库。

## 直接试试

**整项目**　`$game-creator 用 Godot 4 做一款俯视角夜航送信游戏。请派子 Agent 并行做关卡、美术和独立 QA。先实现能投递、失败后可恢复的第一关，给我运行入口和测试结果。`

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
