#!/usr/bin/env python3
"""戒烟追踪脚本。"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

DEFAULT_DATA_FILE = (
    Path.home() / ".config" / "quit-smoking" / "quit_smoking_data.json"
)
DATA_FILE = Path(os.environ.get("QUIT_SMOKING_DATA_FILE", str(DEFAULT_DATA_FILE))).expanduser()

PHASES = [
    (0, 3, "第 0-3 天", "戒断高峰期，目标是硬扛每一波烟瘾，少碰酒、熬夜和强触发场景"),
    (4, 14, "第 4-14 天", "开始抓规律，重点记录触发因素并固定替代动作"),
    (15, 90, "第 15-90 天", "容易松劲，重点防“就一根”和酒局、社交、压力复吸"),
    (91, 99999, "90 天后", "从“正在戒烟”切到“我是不抽烟的人”，继续防偶发性回头抽"),
]

REWARD_MILESTONES = {
    1: "今天先给自己一个小奖励，比如一瓶喜欢的饮料。",
    3: "撑到第 3 天了，可以用省下的钱买个小东西。",
    7: "一周了，建议做一次明确奖励，别让大脑只记得难受。",
    14: "两周节点值得庆祝，做一个你能明显感受到的奖励。",
    30: "满 30 天，允许一次更像样的奖励。",
}

TRIGGER_KEYWORDS = {
    "饭后": ["饭后", "吃完", "餐后"],
    "咖啡/茶": ["咖啡", "茶"],
    "酒精": ["酒", "喝酒", "酒局", "啤酒", "白酒"],
    "压力": ["压力", "烦", "焦虑", "崩", "开会", "工作"],
    "社交": ["朋友", "同事", "聚会", "社交", "别人抽"],
    "熬夜": ["熬夜", "夜里", "困", "睡不着"],
    "开车": ["开车", "车里", "路上"],
}

HEALTH_MILESTONES = [
    (0, "心率和血压开始下降"),
    (1, "血液一氧化碳水平正常化"),
    (3, "心脏病发作风险开始下降"),
    (30, "肺功能开始改善"),
    (90, "咳嗽和呼吸急促减少"),
    (365, "冠心病风险降低50%"),
    (1825, "中风风险降至非吸烟者水平"),
    (3650, "肺癌死亡率降低50%"),
    (5475, "冠心病风险与非吸烟者相同"),
]


def default_data() -> dict[str, Any]:
    return {
        "quit_date": None,
        "cigarettes_per_day_before": 0,
        "price_per_pack": 0.0,
        "cravings_logged": [],
        "relapses": [],
        "notes": [],
    }



def load_data() -> dict[str, Any]:
    if not DATA_FILE.exists():
        return default_data()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        merged = default_data()
        merged.update(data)
        return merged
    except (json.JSONDecodeError, OSError) as exc:
        print(f"❌ 读取数据失败: {exc}")
        sys.exit(1)



def save_data(data: dict[str, Any]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)



def parse_quit_date(date_str: str) -> datetime:
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        print("❌ 日期格式错误，请使用 YYYY-MM-DD，例如 2026-01-01")
        sys.exit(1)



def current_phase(days_quit: int) -> tuple[str, str]:
    for start, end, title, guidance in PHASES:
        if start <= days_quit <= end:
            return title, guidance
    return PHASES[-1][2], PHASES[-1][3]



def classify_trigger(text: str) -> str:
    lower = text.lower()
    for label, keywords in TRIGGER_KEYWORDS.items():
        if any(k in lower for k in keywords):
            return label
    return "其他"



def reward_suggestion(days_quit: int, money_saved: float) -> str:
    if days_quit in REWARD_MILESTONES:
        return REWARD_MILESTONES[days_quit]
    if days_quit > 0 and money_saved >= 100:
        return "已经攒出一笔像样的钱了，可以拿一小部分做即时奖励。"
    return "先把奖励做小、做快、做具体，不要等“大成就”才奖励自己。"



def top_trigger_summary(data: dict[str, Any]) -> list[tuple[str, int]]:
    bucket = Counter()
    for item in data.get("cravings_logged", []):
        bucket[classify_trigger(item.get("trigger", ""))] += 1
    for item in data.get("relapses", []):
        bucket[classify_trigger(item.get("situation", ""))] += 2
    return bucket.most_common(3)



def cmd_init(args: argparse.Namespace) -> None:
    quit_date = parse_quit_date(args.quit_date)
    if quit_date.date() > datetime.now().date():
        print("❌ 戒烟日期不能晚于今天")
        sys.exit(1)
    if args.cigarettes_per_day <= 0:
        print("❌ 每日吸烟量必须大于 0")
        sys.exit(1)
    if args.price_per_pack <= 0:
        print("❌ 每包烟价格必须大于 0")
        sys.exit(1)

    data = load_data()
    data["quit_date"] = quit_date.strftime("%Y-%m-%d")
    data["cigarettes_per_day_before"] = args.cigarettes_per_day
    data["price_per_pack"] = args.price_per_pack
    save_data(data)

    print(f"✅ 戒烟日期设置为: {data['quit_date']}")
    print(f"📊 戒烟前每日吸烟: {args.cigarettes_per_day} 支")
    print(f"💰 每包烟价格: ¥{args.price_per_pack:.2f}")
    print(f"🗂️ 数据文件: {DATA_FILE}")
    print("📌 前 72 小时通常最难熬，先把这几天顶过去。")



def cmd_craving(args: argparse.Namespace) -> None:
    if not 1 <= args.intensity <= 10:
        print("❌ 烟瘾强度必须在 1 到 10 之间")
        sys.exit(1)
    data = load_data()
    trigger_label = classify_trigger(args.trigger.strip())
    data["cravings_logged"].append(
        {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "intensity": args.intensity,
            "trigger": args.trigger.strip(),
            "trigger_label": trigger_label,
            "coping_strategy": args.coping_strategy.strip(),
            "overcome": True,
        }
    )
    save_data(data)
    print(f"✅ 已记录烟瘾发作 (强度: {args.intensity}/10)")
    print(f"🏷️ 触发分类: {trigger_label}")



def cmd_relapse(args: argparse.Namespace) -> None:
    if args.cigarettes_smoked <= 0:
        print("❌ 复吸数量必须大于 0")
        sys.exit(1)
    data = load_data()
    trigger_label = classify_trigger(args.situation.strip())
    data["relapses"].append(
        {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "cigarettes_smoked": args.cigarettes_smoked,
            "situation": args.situation.strip(),
            "trigger_label": trigger_label,
        }
    )
    save_data(data)
    print("⚠️ 已记录复吸情况")
    print(f"🏷️ 触发分类: {trigger_label}")
    print("💪 这是失手，不是判死刑，接下来该做的是复盘。")



def cmd_note(args: argparse.Namespace) -> None:
    data = load_data()
    data["notes"].append(
        {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "content": args.content.strip(),
        }
    )
    save_data(data)
    print("✅ 笔记已保存")



def cmd_stats(_: argparse.Namespace) -> None:
    data = load_data()
    quit_date_raw = data.get("quit_date")
    if not quit_date_raw:
        print("❌ 尚未设置戒烟日期，先运行 init")
        return

    quit_date = parse_quit_date(quit_date_raw)
    now = datetime.now()
    days_quit = (now.date() - quit_date.date()).days
    cigarettes_per_day = int(data.get("cigarettes_per_day_before", 0))
    price_per_pack = float(data.get("price_per_pack", 0.0))
    packs_not_smoked = (cigarettes_per_day * days_quit) / 20 if days_quit > 0 else 0
    money_saved = packs_not_smoked * price_per_pack
    cigarettes_not_smoked = cigarettes_per_day * days_quit
    phase_title, phase_guidance = current_phase(days_quit)

    next_milestone = None
    for days, milestone in HEALTH_MILESTONES:
        if days_quit < days:
            next_milestone = (days, milestone)
            break

    print("\n" + "=" * 50)
    print("🎉 戒烟统计报告")
    print("=" * 50)
    print(f"📅 戒烟天数: {days_quit} 天")
    print(f"🧭 当前阶段: {phase_title}")
    print(f"💰 已节省: ¥{money_saved:.2f}")
    print(f"🚭 少抽香烟: {max(0, int(cigarettes_not_smoked))} 支")
    print(f"📦 少买烟包: {max(0, packs_not_smoked):.1f} 包")
    print(f"🗂️ 数据文件: {DATA_FILE}")
    print(f"\n📌 当前阶段重点: {phase_guidance}")

    if next_milestone:
        days_to_go = next_milestone[0] - days_quit
        print(f"\n🏃 下一个健康里程碑: {next_milestone[1]}")
        print(f"   还有 {days_to_go} 天")

    cravings = data.get("cravings_logged", [])
    if cravings:
        recent_cravings = [
            c for c in cravings if datetime.fromisoformat(c["timestamp"]) > now - timedelta(days=7)
        ]
        avg_intensity = sum(c["intensity"] for c in recent_cravings) / len(recent_cravings) if recent_cravings else 0
        print(f"\n📊 过去7天烟瘾发作次数: {len(recent_cravings)}")
        if recent_cravings:
            print(f"📊 过去7天平均强度: {avg_intensity:.1f}/10")
        print(f"📊 总记录烟瘾发作次数: {len(cravings)}")

    top_triggers = top_trigger_summary(data)
    if top_triggers:
        print("\n⚠️ 当前高风险触发:")
        for label, count in top_triggers:
            print(f"- {label}: {count}")

    relapses = data.get("relapses", [])
    if relapses:
        print(f"\n⚠️ 复吸记录: {len(relapses)} 次")

    print(f"\n🎁 奖励建议: {reward_suggestion(days_quit, money_saved)}")
    print("=" * 50)



def cmd_history(_: argparse.Namespace) -> None:
    data = load_data()
    print("\n📔 戒烟日记历史")
    print("=" * 50)
    print(f"🗂️ 数据文件: {DATA_FILE}")

    cravings = data.get("cravings_logged", [])
    if cravings:
        print(f"\n🌊 烟瘾发作记录 ({len(cravings)} 次):")
        for c in cravings[-5:]:
            ts = datetime.fromisoformat(c["timestamp"])
            print(f"  [{ts.strftime('%m-%d %H:%M')}] 强度{c['intensity']}/10 - {c['trigger']} ({c.get('trigger_label','其他')})")

    relapses = data.get("relapses", [])
    if relapses:
        print(f"\n⚠️ 复吸记录 ({len(relapses)} 次):")
        for r in relapses[-5:]:
            ts = datetime.fromisoformat(r["timestamp"])
            print(f"  [{ts.strftime('%m-%d %H:%M')}] {r['cigarettes_smoked']} 支 - {r['situation']} ({r.get('trigger_label','其他')})")

    notes = data.get("notes", [])
    if notes:
        print(f"\n📝 笔记 ({len(notes)} 条):")
        for n in notes[-5:]:
            ts = datetime.fromisoformat(n["timestamp"])
            print(f"  [{ts.strftime('%Y-%m-%d %H:%M')}] {n['content'][:80]}")
    print("=" * 50)



def cmd_review(_: argparse.Namespace) -> None:
    data = load_data()
    cravings = data.get("cravings_logged", [])
    relapses = data.get("relapses", [])
    if not cravings and not relapses:
        print("❌ 还没有足够记录可复盘")
        return

    print("\n🧠 戒烟复盘")
    print("=" * 50)
    top_triggers = top_trigger_summary(data)
    if top_triggers:
        print("高频触发:")
        for label, count in top_triggers:
            print(f"- {label}: {count}")
    if cravings:
        recent = cravings[-5:]
        print("\n最近几次烟瘾:")
        for item in recent:
            print(f"- {item['trigger']} -> {item['coping_strategy']}")
    if relapses:
        print("\n最近复吸场景:")
        for item in relapses[-3:]:
            print(f"- {item['situation']}")

    print("\n建议复盘 4 个问题:")
    print("1. 前 30 分钟发生了什么？")
    print("2. 触发因素是什么？")
    print("3. 当时有没有替代动作？")
    print("4. 下次最早拦哪一步？")

    if top_triggers:
        main_trigger = top_triggers[0][0]
        print(f"\n当前最该先拦的是: {main_trigger}")
    print("=" * 50)



def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="戒烟进度追踪")
    sub = parser.add_subparsers(dest="command")

    p_init = sub.add_parser("init", help="设置戒烟日期")
    p_init.add_argument("quit_date", help="戒烟日期，格式 YYYY-MM-DD")
    p_init.add_argument("cigarettes_per_day", type=int, help="戒烟前每日吸烟量")
    p_init.add_argument("price_per_pack", type=float, help="每包烟价格")
    p_init.set_defaults(func=cmd_init)

    p_craving = sub.add_parser("craving", help="记录烟瘾发作")
    p_craving.add_argument("intensity", type=int, help="烟瘾强度 1-10")
    p_craving.add_argument("trigger", help="触发因素")
    p_craving.add_argument("coping_strategy", help="应对方式")
    p_craving.set_defaults(func=cmd_craving)

    p_relapse = sub.add_parser("relapse", help="记录复吸")
    p_relapse.add_argument("cigarettes_smoked", type=int, help="吸烟数量")
    p_relapse.add_argument("situation", help="情境描述")
    p_relapse.set_defaults(func=cmd_relapse)

    p_stats = sub.add_parser("stats", help="查看统计")
    p_stats.set_defaults(func=cmd_stats)

    p_note = sub.add_parser("note", help="添加笔记")
    p_note.add_argument("content", help="笔记内容")
    p_note.set_defaults(func=cmd_note)

    p_history = sub.add_parser("history", help="查看历史")
    p_history.set_defaults(func=cmd_history)

    p_review = sub.add_parser("review", help="复盘触发模式")
    p_review.set_defaults(func=cmd_review)

    return parser



def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not getattr(args, "command", None):
        parser.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
