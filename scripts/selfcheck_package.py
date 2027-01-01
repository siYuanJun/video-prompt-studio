#!/usr/bin/env python3
"""产出包自检：校验交付出去的提示词包是否满足本技能的输出契约。

与 selfcheck.py 的分工：
    selfcheck.py         校验本仓库自身结构（缺件、frontmatter、manifest、evals 数量）
    selfcheck_package.py 校验产出包（九件、声音三段、台词字数、负面词冲突、镜号连续）

用法：
    python3 scripts/selfcheck_package.py <包目录> [--min-duration 5 --max-duration 15] [--json]

段长读取：每段提示词第一行 `时长 N 秒。`（推荐）或开头的 `N 秒。`；缺省才回退 --duration。
所选视频模型 用 `--min-duration 5 --max-duration 15`；Seedance / 可灵按平台上限改。
WARN 是提醒不是判决：段长/台词密度等默认启发式允许作者按内容取舍，在包内写明理由即可；ERROR 才是必须修的（平台范围/机读契约/九件/负面冲突/台词上限）。

退出码：0 = 无错误（可带警告）；1 = 有错误。
"""
import argparse
import glob
import json
import os
import re
import sys

NINE = ["场景", "人物", "动作", "镜头", "光影", "转场", "风格", "声音", "负面"]
SOUND = ["对白", "环境音", "音效节点"]
ASPECT = ["9:16", "16:9", "21:9"]
# 走「半写实电影卡通」路线时，负面词里出现这些会自相矛盾（动画风格要保留卡通质感）
CARTOON_CONFLICT = ["卡通", "动漫", "插画"]
QUOTE = re.compile(r"\u201c([^\u201d]*)\u201d")  # 中文引号 “...”
PUNCT = "，,。、；;：:！!？?…·～~ \n\t\"'（）()《》"
DURATION_RE = re.compile(r"^\s*(?:时长\s*[:：]?\s*)?([0-9]+(?:\.[0-9]+)?)\s*秒")


def char_len(s):
    return len([c for c in s if c not in PUNCT])


def read_duration(text):
    """Read `时长 N 秒。` from the first non-empty line. Returns (seconds|None, has_label, first_line)."""
    line = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
    m = DURATION_RE.match(line)
    if not m:
        return None, False, line
    return float(m.group(1)), ("时长" in line[:m.end()]), line


def load_shots(package_dir):
    prompts_dir = os.path.join(package_dir, "prompts")
    files = sorted(glob.glob(os.path.join(prompts_dir, "*.txt")))
    if not files:
        files = sorted(glob.glob(os.path.join(package_dir, "*.txt")))
    return files


def check_shot(path, max_lines, cfg_max_lines):
    errors, warnings = [], []
    text = open(path, encoding="utf-8").read()
    name = os.path.basename(path)

    missing = [k for k in NINE if k + "\uff1a" not in text]  # 全角冒号
    if missing:
        errors.append("%s 缺九件：%s" % (name, "、".join(missing)))

    sound = text.split("\u58f0\u97f3\uff1a", 1)[1] if "\u58f0\u97f3\uff1a" in text else ""
    miss_sound = [s for s in SOUND if s not in sound]
    if miss_sound:
        errors.append("%s 声音段缺：%s（应分对白/环境音/音效节点）" % (name, "、".join(miss_sound)))

    if not any(a in text for a in ASPECT):
        warnings.append("%s 未写明画幅（9:16 / 16:9 / 21:9）" % name)

    neg = text.split("\u8d1f\u9762\uff1a", 1)[1] if "\u8d1f\u9762\uff1a" in text else ""
    if not neg.strip():
        errors.append("%s 负面词为空" % name)
    if "半写实电影卡通" in text:
        bad = [c for c in CARTOON_CONFLICT if c in neg]
        if bad:
            errors.append("%s 走卡通路线，负面词却含 %s（自相矛盾，须删）" % (name, "、".join(bad)))

    # 只把「对白」那一段里的引号算台词，环境音里的拟声词不算
    dialogue = sound.split("\u73af\u5883\u97f3", 1)[0] if "\u73af\u5883\u97f3" in sound else sound
    lines = [q for q in QUOTE.findall(dialogue) if char_len(q) >= 2]
    for q in lines:
        if char_len(q) > max_lines:
            errors.append("%s 台词 %d 字，超上限 %d 字：「%s」" % (name, char_len(q), max_lines, q))
    return errors, warnings, lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("package_dir")
    ap.add_argument("--duration", type=float, default=5.0, help="回退时长（仅当提示词首行没写 时长 N 秒）")
    ap.add_argument("--min-duration", type=float, default=3.0, help="单段最短秒数（所选模型 传 5）")
    ap.add_argument("--max-duration", type=float, default=30.0, help="单段最长秒数（所选模型 传 15；Seedance/可灵 30）")
    ap.add_argument("--max-lines", type=int, default=12, help="单句台词字数上限")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root = args.package_dir
    if not os.path.isdir(root):
        print("FAIL 包目录不存在：%s" % root)
        return 1

    files = load_shots(root)
    if not files:
        print("FAIL 未找到镜次提示词（prompts/*.txt）")
        return 1

    errors, warnings, line_report, shot_counts, durations, dur_rows = [], [], [], [], [], []
    for f in files:
        e, w, lines = check_shot(f, args.max_lines, None)
        errors += e
        warnings += w
        shot_counts.append(len(lines))
        line_report.append((os.path.basename(f), lines))
        text = open(f, encoding="utf-8").read()
        dur, has_label, first = read_duration(text)
        name = os.path.basename(f)
        if dur is None:
            dur = float(args.duration)
            warnings.append("%s 首行未写 `时长 N 秒。`，按 --duration=%.1f 计（应写明本段时长）" % (name, dur))
        else:
            if not has_label:
                warnings.append("%s 首行是 `%.1f 秒。`；建议写成 `时长 %.1f 秒。` 防歧义" % (name, dur, dur))
            if dur < args.min_duration or dur > args.max_duration:
                errors.append("%s 时长 %.1f 秒超出范围 [%.1f, %.1f] 秒（所选模型 5–15；其它平台按上限调 --max-duration）" % (name, dur, args.min_duration, args.max_duration))
        durations.append(dur)
        dur_rows.append((name, dur))
    # seam handoff hints: for a multi-shot film, warn if no prompt carries a handoff word at all
    if len(files) > 1:
        joined = "".join(open(f, encoding="utf-8").read() for f in files)
        if not any(k in joined for k in ("承接", "接缝", "收尾", "停在", "继续")):
            warnings.append("多段片未发现接缝承接词（承接/收尾/停在/继续…）；请按 references/seam-continuity.md 核对接缝表")

    # 镜号连续性
    nums = []
    for f in files:
        m = re.search(r"s(\d+)", os.path.basename(f))
        if m:
            nums.append(int(m.group(1)))
    if nums:
        expect = list(range(1, len(nums) + 1))
        if sorted(nums) != expect:
            errors.append("镜号不连续：实际 %s，应为 %s" % (sorted(nums), expect))

    # 台词总量（系列规则：三镜≤2 句、六镜≤4 句、九镜≤6 句、十二镜≤8 句）
    total_lines = sum(shot_counts)
    cap = max(2, round(len(files) * 2 / 3.0))
    if total_lines > cap:
        warnings.append("台词共 %d 句，%d 镜建议不超过 %d 句" % (total_lines, len(files), cap))

    total_sec = sum(durations)
    same = len(set(round(d, 3) for d in durations)) == 1
    # 封面提示词（默认：电影海报式 key art + 片名艺术字 + 片中台词副句；9:16 + 3:4）：
    # 存在则校验；旧包没有不报错，只提示。
    cover_report = {}
    for ratio in ("9x16", "3x4"):
        cp = os.path.join(root, "covers", ratio + ".txt")
        if os.path.isfile(cp):
            ctext = open(cp, encoding="utf-8").read().strip()
            if not ctext:
                errors.append("covers/%s.txt 为空（封面提示词应写纯正文）" % ratio)
            else:
                if any(k in ctext for k in ("不出现任何文字", "不出现文字", "画面内不要文字", "画面里不要文字", "无文字")):
                    warnings.append("covers/%s.txt 写了“无文字/不出现任何文字”：视频镜头才无字；封面默认必须有片名艺术字（见 references/cover-prompts.md）" % ratio)
                if not any(k in ctext for k in ("片名", "题字", "书法", "标题", "文字层")):
                    warnings.append("covers/%s.txt 未写片名艺术字/文字层；封面默认必须有与视频表达相关的片名艺术字（见 references/cover-prompts.md）" % ratio)
                if not any(k in ctext for k in ("其他文字", "其他任何文字", "只允许出现", "只出现", "不要落款", "不要额外")):
                    warnings.append("covers/%s.txt 未约束“只允许片名/副句/印章，其他文字不要”；出图后要逐字检查" % ratio)
            cover_report[ratio] = {"exists": True, "chars": len(ctext), "file": cp}
        else:
            cover_report[ratio] = {"exists": False, "file": cp}
    covers_present = sum(1 for v in cover_report.values() if v.get("exists"))
    design_ok = os.path.isfile(os.path.join(root, "covers", "设计.md"))
    cover_report["design"] = {"exists": design_ok, "file": os.path.join(root, "covers", "设计.md")}
    covers_note = ""
    if covers_present == 2:
        covers_note = "封面提示词：9:16 ✓ / 3:4 ✓（covers/）" + (" + 设计 ✓" if design_ok else "")
        if not design_ok:
            warnings.append("缺 covers/设计.md（封面 brief：片名/情绪命题/主视觉来源/文字层）")
    elif covers_present == 1:
        warnings.append("covers/ 只有一种比例；默认应同时有 covers/9x16.txt 与 covers/3x4.txt")
    else:
        covers_note = "封面提示词：未提供（旧包可后补；新包默认应写 covers/设计.md、covers/9x16.txt 与 covers/3x4.txt）"
    summary = {
        "package": os.path.abspath(root),
        "shots": len(files),
        "shot_durations": [round(d, 3) for d in durations],
        "shot_duration_sec": round(durations[0], 3) if same else "mixed",
        "total_sec": round(total_sec, 3),
        "total_frames_if_24fps": round(total_sec * 24),
        "duration_range": [args.min_duration, args.max_duration],
        "dialogue_total": total_lines,
        "covers": cover_report,
        "errors": errors,
        "warnings": warnings,
        "ok": not errors,
    }

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        for (name, lines), (_, dur) in zip(line_report, dur_rows):
            print("  %-14s %5.1fs  台词 %d 句 %s" % (name, dur, len(lines), " / ".join("\u201c%s\u201d" % x for x in lines)))
        print("镜数 %d | 每段 %s 秒 | 合计 %s 秒（24fps 约 %d 帧；实际帧数以生成器输出为准）"
              % (len(files), " / ".join("%g" % d for d in durations), ("%g" % total_sec), round(total_sec * 24)))
        if covers_note:
            print(covers_note)
        for w in warnings:
            print("WARN " + w)
        for e in errors:
            print("FAIL " + e)
        print("结果：%s（错误 %d / 警告 %d）" % ("PASS" if not errors else "FAIL", len(errors), len(warnings)))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
