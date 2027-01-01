#!/usr/bin/env python3
"""提示词落定闸（Prompt Lock Gate）。

规矩：视频生成前，提示词必须先落成文档里的「可灌块」，由用户核验，然后把块原文
逐字灌进模型的 prompt 字段。没落定、没核验、灌进去的字和核验过的块不一致，一律不许生成。

用法：
  python3 scripts/gate_prompt_lock.py check  <项目目录>
  python3 scripts/gate_prompt_lock.py seal   <项目目录>
  python3 scripts/gate_prompt_lock.py approve <项目目录> --block "段 A" --user-quote "用户原话"
  python3 scripts/gate_prompt_lock.py verify <项目目录> --block "段 A" --prompt-file 提交的提示词.txt

退出码：0 通过；1 拦下（不许生成）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

CST = timezone(timedelta(hours=8))
GATE_DIR = ".gate"

# 可灌块必须自带的硬证据（缺一条就说明是残缺提示词）
REQUIRED_MARKERS = (
    ("规格", "【规格】"),
    ("负面段", "禁止"),
)


def now_cst() -> str:
    return datetime.now(CST).strftime("%Y-%m-%d %H:%M CST")


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def find_doc(project_dir: Path) -> Path:
    cands = list(project_dir.glob("提示词包*.md"))
    if not cands:
        die(f"找不到提示词文档：{project_dir}/提示词包*.md —— 没落文档就生成，直接拦。")
    # 优先认含「可灌块」小节的那份；多份都能灌时取最后修改的；一份都没有就直接拦
    usable = [p for p in cands if "可灌块" in p.read_text(encoding="utf-8")]
    if not usable:
        die(f"{', '.join(p.name for p in cands)} 里都没有 `### 可灌块` 小节 —— 提示词没落定，不许生成。")
    usable.sort(key=lambda p: p.stat().st_mtime)
    doc = usable[-1]
    if len(usable) > 1:
        print(f"[提示] 有 {len(usable)} 份可灌文档，取最新修改的 {doc.name}；其余："
              + ", ".join(p.name for p in usable[:-1]))
    return doc


def die(msg: str, code: int = 1):
    print(f"[不许生成] {msg}")
    sys.exit(code)


def parse_blocks(md_path: Path) -> dict[str, str]:
    """返回 {块标签: 块正文}。

    只认 '### 可灌块...' 小节下面的围栏块，避免把普通的负面清单代码块误当可灌块。
    标签取该小节所属的 '## ' 标题主名（如「段 A」）。
    """
    text = md_path.read_text(encoding="utf-8")
    blocks: dict[str, str] = {}
    h2 = ""
    h3 = ""
    in_fence = False
    buf: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("## "):
            h2, h3 = s[3:].strip(), ""
        elif s.startswith("### "):
            h3 = s[4:].strip()
        if s.startswith("```"):
            if not in_fence:
                in_fence = True
                buf = []
            else:
                in_fence = False
                body = "\n".join(buf).strip()
                if body and "可灌块" in h3:
                    blocks[label_of(h2 or h3)] = body
            continue
        if in_fence:
            buf.append(line)
    return blocks


def label_of(heading: str) -> str:
    head = re.split(r"[｜|]", heading)[0].strip()
    return head or "未命名块"


def gate_path(project_dir: Path) -> Path:
    return project_dir / GATE_DIR / "prompt-lock.json"


def load_gate(project_dir: Path) -> dict:
    p = gate_path(project_dir)
    if not p.exists():
        return {"blocks": {}}
    return json.loads(p.read_text(encoding="utf-8"))


def save_gate(project_dir: Path, data: dict) -> None:
    p = gate_path(project_dir)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def check_markers(label: str, body: str) -> list[str]:
    problems = []
    for name, marker in REQUIRED_MARKERS:
        if marker not in body:
            problems.append(f"{label}：可灌块缺「{marker}」（{name}）")
    if len(body) < 200:
        problems.append(f"{label}：可灌块只有 {len(body)} 字，短到不可能承载一段视频")
    return problems


def cmd_check(project_dir: Path) -> int:
    doc = find_doc(project_dir)
    blocks = parse_blocks(doc)
    if not blocks:
        die(f"{doc.name} 里没有可灌块（```  围起来的那段正文）")
    gate = load_gate(project_dir)
    problems: list[str] = []
    print(f"文档：{doc}")
    for label, body in blocks.items():
        h = sha256(body)
        rec = gate["blocks"].get(label)
        problems += check_markers(label, body)
        if not rec:
            problems.append(f"{label}：未封存（先跑 seal）")
            status = "未封存"
        elif rec.get("sha256") != h:
            problems.append(f"{label}：封存后正文被改过（封存 {rec['sha256'][:8]} / 现在 {h[:8]}），要重新 seal 并重新核验")
            status = "已改动"
        elif not rec.get("approved"):
            problems.append(f"{label}：用户尚未核验")
            status = "待核验"
        else:
            status = f"已核验 {rec.get('approved_at', '')}"
        print(f"  - {label}: {len(body)} 字  sha {h[:8]}  {status}")
    if problems:
        print("\n拦下：")
        for p in problems:
            print(f"  ✗ {p}")
        return 1
    print("\n通过：可灌块已落定且经用户核验。灌入时必须逐字原文，禁止改写。")
    return 0


def cmd_seal(project_dir: Path) -> int:
    doc = find_doc(project_dir)
    blocks = parse_blocks(doc)
    if not blocks:
        die(f"{doc.name} 里没有可灌块")
    gate = load_gate(project_dir)
    for label, body in blocks.items():
        old = gate["blocks"].get(label) or {}
        h = sha256(body)
        changed = old.get("sha256") not in (None, h)
        gate["blocks"][label] = {
            "sha256": h,
            "chars": len(body),
            "sealed_at": now_cst(),
            # 正文一变，旧核验立即作废
            "approved": False if changed else bool(old.get("approved")),
            "approved_at": None if changed else old.get("approved_at"),
            "user_quote": None if changed else old.get("user_quote"),
        }
        print(f"封存 {label}  sha {h[:8]}  {len(body)} 字" + ("（正文已变，旧核验作废）" if changed else ""))
    save_gate(project_dir, gate)
    print(f"\n写入 {gate_path(project_dir)}")
    print("下一步：把块原文贴给用户核验，拿到用户明确同意后再跑 approve。")
    return 0


def cmd_approve(project_dir: Path, label: str, quote: str) -> int:
    doc = find_doc(project_dir)
    blocks = parse_blocks(doc)
    if label not in blocks:
        die(f"{doc.name} 里没有「{label}」这个块；现有：{', '.join(blocks)}")
    body = blocks[label]
    problems = check_markers(label, body)
    if problems:
        die("块本身不合格，不能核验：\n  " + "\n  ".join(problems))
    gate = load_gate(project_dir)
    h = sha256(body)
    rec = gate["blocks"].get(label) or {}
    if rec.get("sha256") != h:
        die(f"「{label}」还没封存或封存后改过，先跑 seal 再 approve")
    if not quote.strip():
        die("必须带 --user-quote，写明用户核验时说的原话（例：'这个可以，就按这个'）")
    rec.update({"approved": True, "approved_at": now_cst(), "user_quote": quote.strip()})
    gate["blocks"][label] = rec
    save_gate(project_dir, gate)
    print(f"核验通过：{label}  sha {h[:8]}")
    print(f"用户原话：{quote.strip()}")
    print("生成时必须逐字使用这一版正文；正文一改，本核验自动作废。")
    return 0


def cmd_verify(project_dir: Path, label: str, prompt_file: Path) -> int:
    doc = find_doc(project_dir)
    blocks = parse_blocks(doc)
    if label not in blocks:
        die(f"{doc.name} 里没有「{label}」这个块")
    if not prompt_file.exists():
        die(f"找不到提交文件：{prompt_file}")
    submitted = prompt_file.read_text(encoding="utf-8").strip()
    sealed = blocks[label]
    gate = load_gate(project_dir)
    rec = gate["blocks"].get(label) or {}
    if not rec.get("approved"):
        die(f"「{label}」未经用户核验，不许生成")
    if rec.get("sha256") != sha256(sealed):
        die(f"「{label}」库里的块封存后被改过，核验作废，重新 seal+approve")
    if sha256(submitted) != rec["sha256"]:
        die(
            "提交的提示词和用户核验过的那一版不是同一份字。\n"
            f"  核验版 {rec['sha256'][:8]} / {len(sealed)} 字\n"
            f"  提交版 {sha256(submitted)[:8]} / {len(submitted)} 字\n"
            "  临场改写=跳过核验，一律拦。要么改回原文，要么让用户重新核验。"
        )
    print(f"通过：提交内容与用户核验版逐字一致（{label}，{len(submitted)} 字）。可以生成。")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="提示词落定闸")
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name in ("check", "seal"):
        p = sub.add_parser(name)
        p.add_argument("project_dir")

    p = sub.add_parser("approve")
    p.add_argument("project_dir")
    p.add_argument("--block", required=True)
    p.add_argument("--user-quote", required=True)

    p = sub.add_parser("verify")
    p.add_argument("project_dir")
    p.add_argument("--block", required=True)
    p.add_argument("--prompt-file", required=True)

    a = ap.parse_args()
    d = Path(a.project_dir).expanduser().resolve()
    if not d.is_dir():
        die(f"目录不存在：{d}")

    if a.cmd == "check":
        return cmd_check(d)
    if a.cmd == "seal":
        return cmd_seal(d)
    if a.cmd == "approve":
        return cmd_approve(d, a.block, a.user_quote)
    return cmd_verify(d, a.block, Path(a.prompt_file).expanduser().resolve())


if __name__ == "__main__":
    sys.exit(main())
