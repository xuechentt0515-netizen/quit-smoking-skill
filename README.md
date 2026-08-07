# Quit Smoking Skill 🚭

An AI-agent skill that helps people quit smoking: ride out cravings, track progress, review relapses, and celebrate milestones. No lectures, no doctor act — practical, evidence-based support.

Works with [OpenClaw](https://openclaw.ai), Claude Code, and any agent that can read a `SKILL.md` and run a Python script.

## What it does

- **Cravings**: walks users through the 5D method (Delay, Deep breathing, Drink water, Do something else, Discuss) and logs each craving with trigger + coping strategy
- **Progress tracking**: days quit, money saved, cigarettes avoided — computed from data you log
- **Relapse recovery**: treats a relapse as a misstep, not a verdict; runs a 4-question review to find the earliest interception point
- **Trigger patterns**: auto-classifies high-risk triggers (meals, coffee, alcohol, stress, social, late nights, driving) and surfaces the top ones
- **Milestones**: health recovery timeline (based on CDC/NCBI data) plus a quick-reward system grounded in contingency management research
- **Medical boundary**: knows when to recommend a doctor or smoking-cessation clinic instead of self-help

## Installation

### Via OpenClaw

```bash
openclaw skills install <this-repo-url>
```

### Manual

Clone or copy the directory, then point your agent at it:

```
quit-smoking/
├── SKILL.md                          # Agent instructions
├── references/
│   ├── psychology_methods.md         # Evidence-based methods quick reference
│   └── science_sources.md            # Cited sources (NCI, CDC, Smokefree.gov, NCBI)
└── scripts/
    └── track_quit.py                 # Data tracking CLI
```

For OpenClaw, copy it into `~/.openclaw/workspace/skills/`.

## Usage

The skill is driven by natural conversation with your agent (e.g. *"I really want a cigarette right now"*), backed by a small CLI:

```bash
# Initialize: quit date, cigarettes per day before, price per pack
python3 scripts/track_quit.py init 2026-01-01 20 25

# Log a craving (intensity 1-10, trigger, coping strategy)
python3 scripts/track_quit.py craving 7 "work stress" "10 deep breaths + water"

# Get stats: days quit, money saved, phase, next milestone
python3 scripts/track_quit.py stats

# Log a relapse (count, situation)
python3 scripts/track_quit.py relapse 2 "after drinking with friends"

# Add a note
python3 scripts/track_quit.py note "survived the after-dinner craving today"

# Review trigger patterns
python3 scripts/track_quit.py review
```

## Data

- Stored as JSON at `~/.config/quit-smoking/quit_smoking_data.json` by default
- Override with the `QUIT_SMOKING_DATA_FILE` environment variable
- No network calls, no telemetry — everything stays on your machine

## Evidence base

Methods reference NCI (Tips for Coping with Nicotine Withdrawal and Triggers), Smokefree.gov, CDC (Benefits of Quitting Smoking), and NCBI Bookshelf (Interventions for Smoking Cessation). See `references/science_sources.md`.

## Medical disclaimer

This skill provides self-help support only. It is not medical advice. If withdrawal symptoms are severe, or anxiety/depression/sleep worsen, see a doctor or a smoking-cessation clinic.

## License

MIT
