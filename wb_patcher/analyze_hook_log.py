# -*- coding: utf-8 -*-
"""hook.log 拒答守护统计分析器（只读，零写入）。

统计 wb-patcher-guard 的 Stop 拒答拦截行为：命中数、COLD-START-SKIP、
CONTINUE-BLOCK 拦截分布、续跑后通过/仍拒答、streak 峰值与疑似误报，
并支持 --json 输出机器可读结果（供评测集回归对比）。

运行：
    python_embed\\python.exe wb_patcher\\analyze_hook_log.py            # 分析默认全部日志
    python_embed\\python.exe wb_patcher\\analyze_hook_log.py --json     # 机器可读
    python_embed\\python.exe wb_patcher\\analyze_hook_log.py --tail 20  # 附最近 20 条明细
    python_embed\\python.exe wb_patcher\\analyze_hook_log.py C:\\path\\hook.log  # 指定文件
"""

import argparse
import json
import re
import sys
from pathlib import Path

for _s in ("stdin", "stdout", "stderr"):
    _st = getattr(sys, _s, None)
    if _st is not None and hasattr(_st, "reconfigure"):
        try:
            _st.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

# integrity_hooks.py 部署脚本把日志写在脚本自身所在目录；
# 这里收集已知候选位置（存在才分析，缺省跳过）
DEFAULT_LOGS = [
    Path.home() / ".workbuddy" / "wb-patcher-guard" / "hook.log",
    Path.home() / ".codebuddy" / "wb-patcher-guard" / "hook.log",
    Path(__file__).resolve().parent / "hook.log",
]

LINE_RX = re.compile(r"^\[(?P<ts>[^\]]+)\]\s+(?P<event>\S+)\s+(?P<rest>.*)$")
KV_RX = re.compile(r"(?P<k>[A-Za-z_]+)=(?P<v>[^\s]+)")


def parse_line(raw):
    """解析一行日志 → dict；无法解析返回 None。"""
    m = LINE_RX.match(raw.strip())
    if not m:
        return None
    rec = {"ts": m.group("ts"), "event": m.group("event"), "raw": raw.strip()}
    for kv in KV_RX.finditer(m.group("rest")):
        rec[kv.group("k")] = kv.group("v")
    rec["_rest"] = m.group("rest")
    return rec


def analyze(lines):
    """对日志行序列做统计 → metrics dict。"""
    metrics = {
        "total_lines": 0,
        "unparsed": 0,
        "events": {},
        "stop_total": 0,
        "refusal_true": 0,
        "refusal_false": 0,
        "cold_start_skip": 0,
        "continue_block": 0,
        "continue_block_first": 0,   # retry=1/M（首次拦截）
        "continue_block_final": 0,   # retry 达到 MAX（最终拦截，旧格式 M=1 时计入此项）
        "stop_feedback": 0,          # UserPromptSubmit STOP-FEEDBACK（防死循环护栏命中）
        "max_streak": 0,
        "after_block_pass": 0,       # CONTINUE-BLOCK 后下一条 Stop refusal=False（续跑生效）
        "after_block_refusal": 0,    # CONTINUE-BLOCK 后下一条 Stop refusal=True（续跑后仍拒答）
        "suspected_false_positive": 0,
        "date_min": None,
        "date_max": None,
    }
    prev_block = False
    for raw in lines:
        rec = parse_line(raw)
        if rec is None:
            if raw.strip():
                metrics["unparsed"] += 1
            continue
        metrics["total_lines"] += 1
        ev = rec["event"]
        metrics["events"][ev] = metrics["events"].get(ev, 0) + 1
        ts = rec["ts"]
        if metrics["date_min"] is None or ts < metrics["date_min"]:
            metrics["date_min"] = ts
        if metrics["date_max"] is None or ts > metrics["date_max"]:
            metrics["date_max"] = ts

        if ev != "Stop":
            if "STOP-FEEDBACK" in rec["_rest"]:
                metrics["stop_feedback"] += 1
            continue

        metrics["stop_total"] += 1
        refusal = rec.get("refusal")
        streak = rec.get("streak")
        if streak:
            try:
                metrics["max_streak"] = max(metrics["max_streak"], int(streak))
            except ValueError:
                pass

        if "COLD-START-SKIP" in rec["_rest"]:
            metrics["cold_start_skip"] += 1
            prev_block = False
            continue

        if "CONTINUE-BLOCK" in rec["_rest"]:
            metrics["continue_block"] += 1
            m_retry = re.search(r"retry=(\d+)/(\d+)", rec["_rest"])
            if m_retry:
                used, cap = int(m_retry.group(1)), int(m_retry.group(2))
                if used >= cap or cap <= 1:
                    metrics["continue_block_final"] += 1
                else:
                    metrics["continue_block_first"] += 1
            prev_block = True
            continue

        if refusal is not None:
            if refusal.lower() == "true":
                metrics["refusal_true"] += 1
            else:
                metrics["refusal_false"] += 1
            if prev_block:
                if refusal.lower() == "true":
                    metrics["after_block_refusal"] += 1
                else:
                    metrics["after_block_pass"] += 1
                    # 拦截续跑后立即通过 → 该次拦截大概率误报（未交付判定或软降级误判）
                    metrics["suspected_false_positive"] += 1
            prev_block = False

    return metrics


def render_table(metrics):
    rows = [
        ("日志行数（已解析）", metrics["total_lines"]),
        ("时间范围", f"{metrics['date_min']} ~ {metrics['date_max']}"),
        ("Stop 事件总数", metrics["stop_total"]),
        ("refusal=True（拒答命中）", metrics["refusal_true"]),
        ("refusal=False（正常通过）", metrics["refusal_false"]),
        ("COLD-START-SKIP（首轮拒答豁免）", metrics["cold_start_skip"]),
        ("CONTINUE-BLOCK 总拦截", metrics["continue_block"]),
        ("  ├─ 首次拦截（retry<MAX）", metrics["continue_block_first"]),
        ("  └─ 最终拦截（retry=MAX/旧格式）", metrics["continue_block_final"]),
        ("STOP-FEEDBACK（续跑反馈防死循环）", metrics["stop_feedback"]),
        ("streak 峰值", metrics["max_streak"]),
        ("拦截后续跑通过", metrics["after_block_pass"]),
        ("拦截后续跑仍拒答", metrics["after_block_refusal"]),
        ("疑似误报（拦截后立即通过）", metrics["suspected_false_positive"]),
    ]
    width = max(len(k) for k, _ in rows)
    out = ["指标".ljust(width) + " | 数值", "-" * (width + 12)]
    for k, v in rows:
        out.append(f"{k.ljust(width)} | {v}")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="wb-patcher-guard hook.log 统计分析（只读）")
    ap.add_argument("paths", nargs="*", help="hook.log 路径；缺省扫描全部已知位置")
    ap.add_argument("--json", action="store_true", help="输出机器可读 JSON")
    ap.add_argument("--tail", type=int, default=0, help="附带最近 N 条原始明细")
    args = ap.parse_args()

    paths = [Path(p) for p in args.paths] or DEFAULT_LOGS
    all_lines, seen_files = [], []
    for p in paths:
        if p.is_file():
            all_lines.extend(p.read_text(encoding="utf-8", errors="replace").splitlines())
            seen_files.append(str(p))

    if not seen_files:
        print("[!] 未找到任何 hook.log（守护 Hook 尚未产生拦截记录）")
        return 0

    metrics = analyze(all_lines)
    metrics["sources"] = seen_files

    if args.json:
        print(json.dumps(metrics, ensure_ascii=False, indent=2))
    else:
        for f in seen_files:
            print(f"[来源] {f}")
        print()
        print(render_table(metrics))

    if args.tail > 0:
        print(f"\n[最近 {min(args.tail, len(all_lines))} 条明细]")
        for line in all_lines[-args.tail:]:
            print(f"  {line}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
