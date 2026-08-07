# Quit Smoking Skill / 戒烟助手技能 🚭

An AI-agent skill that helps people quit smoking: ride out cravings, track progress, review relapses, and celebrate milestones. No lectures, no doctor act — practical, evidence-based support.

一个给 AI 智能体用的戒烟支持技能：帮你扛烟瘾、记进度、复盘复吸、庆祝里程碑。不说教，不装医生——务实、有循证依据的陪伴。

Works with [OpenClaw](https://openclaw.ai), Claude Code, and any agent that can read a `SKILL.md` and run a Python script.

适用于 [OpenClaw](https://openclaw.ai)、Claude Code 以及任何能读取 `SKILL.md` 并运行 Python 脚本的智能体。

---

## Features / 功能

**English**

- **Cravings**: walks users through the 5D method (Delay, Deep breathing, Drink water, Do something else, Discuss) and logs each craving with trigger + coping strategy
- **Progress tracking**: days quit, money saved, cigarettes avoided — computed from data you log
- **Relapse recovery**: treats a relapse as a misstep, not a verdict; runs a 4-question review to find the earliest interception point
- **Trigger patterns**: auto-classifies high-risk triggers (meals, coffee, alcohol, stress, social, late nights, driving) and surfaces the top ones
- **Milestones**: health recovery timeline (based on CDC/NCBI data) plus a quick-reward system grounded in contingency management research
- **Medical boundary**: knows when to recommend a doctor or smoking-cessation clinic instead of self-help

**中文**

- **烟瘾应对**：带用户走 5D 法（Delay 拖延、Deep breathing 深呼吸、Drink water 喝水、Do something else 换动作、Discuss 找人说话），并记录每次烟瘾的触发因素和应对方式
- **进度追踪**：戒烟天数、省下的钱、少抽的烟——全部由你记录的数据自动计算
- **复吸复盘**：把复吸当作失手，不是判死刑；用 4 问复盘找到最早能拦住的一步
- **触发模式**：自动归类高风险触发因素（饭后、咖啡、酒精、压力、社交、熬夜、开车），并挑出最该先拦的
- **里程碑**：健康恢复时间线（依据 CDC/NCBI 数据）+ 基于 contingency management 研究的即时奖励机制
- **医疗边界**：知道什么时候该建议去看医生或戒烟门诊，而不是只靠自助

---

## Installation / 安装

### Via OpenClaw / 通过 OpenClaw

```bash
openclaw skills install https://github.com/xuechentt0515-netizen/quit-smoking-skill
```

### Manual / 手动安装

Clone or copy the directory, then point your agent at it. For OpenClaw, copy it into `~/.openclaw/workspace/skills/`.

克隆或复制整个目录，然后让你的智能体指向它。OpenClaw 用户复制到 `~/.openclaw/workspace/skills/` 即可。

```
quit-smoking/
├── SKILL.md                          # Agent instructions / 智能体指令
├── references/
│   ├── psychology_methods.md         # Evidence-based methods quick reference / 循证方法速查
│   └── science_sources.md            # Cited sources (NCI, CDC, Smokefree.gov, NCBI) / 引用来源
└── scripts/
    └── track_quit.py                 # Data tracking CLI / 数据追踪命令行工具
```

---

## Usage / 用法

The skill is driven by natural conversation with your agent (e.g. *"I really want a cigarette right now"*), backed by a small CLI:

技能主要通过和智能体的自然对话驱动（比如"我现在特别想抽一根"），底层由一个小命令行工具支撑：

```bash
# Initialize: quit date, cigarettes per day before, price per pack
# 初始化：戒烟日期、戒烟前每日吸烟量、每包烟价格
python3 scripts/track_quit.py init 2026-01-01 20 25

# Log a craving (intensity 1-10, trigger, coping strategy)
# 记录烟瘾（强度 1-10、触发因素、应对方式）
python3 scripts/track_quit.py craving 7 "work stress" "10 deep breaths + water"

# Get stats: days quit, money saved, phase, next milestone
# 查看统计：天数、省钱、阶段、下一个里程碑
python3 scripts/track_quit.py stats

# Log a relapse (count, situation)
# 记录复吸（数量、情境）
python3 scripts/track_quit.py relapse 2 "after drinking with friends"

# Add a note
# 写笔记
python3 scripts/track_quit.py note "survived the after-dinner craving today"

# Review trigger patterns
# 复盘触发模式
python3 scripts/track_quit.py review
```

---

## Data / 数据

**English**

- Stored as JSON at `~/.config/quit-smoking/quit_smoking_data.json` by default
- Override with the `QUIT_SMOKING_DATA_FILE` environment variable
- No network calls, no telemetry — everything stays on your machine

**中文**

- 默认以 JSON 形式存储在 `~/.config/quit-smoking/quit_smoking_data.json`
- 可用环境变量 `QUIT_SMOKING_DATA_FILE` 覆盖存储位置
- 无网络请求、无遥测——所有数据都留在你自己的机器上

---

## Evidence base / 证据来源

Methods reference NCI (Tips for Coping with Nicotine Withdrawal and Triggers), Smokefree.gov, CDC (Benefits of Quitting Smoking), and NCBI Bookshelf (Interventions for Smoking Cessation). See `references/science_sources.md`.

方法依据 NCI（Nicotine Withdrawal and Triggers 应对指南）、Smokefree.gov、CDC（戒烟收益）与 NCBI Bookshelf（戒烟干预综述）。详见 `references/science_sources.md`。

---

## Medical disclaimer / 医疗免责声明

**English**

This skill provides self-help support only. It is not medical advice. If withdrawal symptoms are severe, or anxiety/depression/sleep worsen, see a doctor or a smoking-cessation clinic.

**中文**

本技能仅提供自助支持，不构成医疗建议。如戒断反应严重，或焦虑、抑郁、失眠持续加重，请就医或咨询戒烟门诊。

---

## License / 许可证

MIT
