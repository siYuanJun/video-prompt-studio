#!/usr/bin/env python3
"""生成前总闸（Gate Before Generate）。

一次跑完五道检查，任意一道不过就返回非 0 —— 调用方（generate_shots / 人工）拿到非 0
必须立刻停，不许发请求、不许花额度：

  1. 包自检    selfcheck_package.py 必须 PASS（九件、声音三段、段长、台词、封面）
  2. 文档一致  提示词包.md 每个可灌块正文，必须与 prompts/sNN.txt 逐字相同
              （防「文档里改过、txt 没跟上」或「临场改写再灌」）
  3. 提示词锁  gate_prompt_lock.py check 必须通过（已封存 + 用户核验过 + 正文没动）
  4. 关键帧    每段的首帧图必须真实存在（--require-keyframes 时）
  5. 封面      covers/设计.md + 至少一个比例提示词

用法：
  python3 scripts/gate_before_generate.py <片目录>
  python3 scripts/gate_before_generate.py <片目录> --require-keyframes
  python3 scripts/gate_before_generate.py <片目录> --kf-dir 关键帧
退出码：0 放行；1 拦下（不许生成）。
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(cmd: list[str]) -> tuple[int, str]:
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr)


def parse_blocks(md: Path) -> dict[str, str]:
    """与 gate_prompt_lock.py 同规则：'## 段 X' 下 '### 可灌块' 里的围栏块。"""
    blocks: dict[str, str] = {}
    h2 = ""
    h3 = ""
    in_fence = False
    buf: list[str] = []
    for line in md.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("## "):
            h2, h3 = s[3:].strip(), ""
        elif s.startswith("### "):
            h3 = s[4:].strip()
        if s.startswith("```"):
            if not in_fence:
                in_fence, buf = True, []
            else:
                in_fence = False
                body = "\n".join(buf).strip()
                if body and "可灌块" in h3:
                    blocks[re.split(r"[｜|]", h2 or h3)[0].strip() or "未命名块"] = body
            continue
        if in_fence:
            buf.append(line)
    return blocks


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--min-duration", type=int, default=5)
    ap.add_argument("--max-duration", type=int, default=15)
    ap.add_argument("--require-keyframes", action="store_true")
    ap.add_argument("--kf-dir", default="关键帧")
    a = ap.parse_args()
    proj = Path(a.project).resolve()
    fails: list[str] = []

    # 1 包自检
    code, out = run([sys.executable, str(HERE / "selfcheck_package.py"), str(proj),
                     "--min-duration", str(a.min_duration), "--max-duration", str(a.max_duration)])
    print("① 包自检：", "PASS" if code == 0 else "FAIL")
    if code != 0:
        fails.append("包自检未过（九件/声音三段/段长/台词/封面）\n" + out.strip())

    # 2 文档与机读文件逐字一致
    doc = proj / "提示词包.md"
    blocks = parse_blocks(doc) if doc.exists() else {}
    shard_names = {k: v for k, v in zip(blocks.keys(), blocks.values())}
    if not blocks:
        fails.append("提示词包.md 里没有可灌块（'## 段 X' + '### 可灌块'）")
    pairs = []
    for txt in sorted((proj / "prompts").glob("s*.txt")):
        body = txt.read_text(encoding="utf-8").strip()
        pairs.append((txt, body))
    if blocks and len(blocks) != len(pairs):
        fails.append(f"可灌块 {len(blocks)} 个 / 镜文件 {len(pairs)} 个，数量对不上")
    mismatch = []
    for (txt, body), blk in zip(pairs, blocks.values()):
        if body.strip() != blk.strip():
            mismatch.append(txt.name)
    print("② 文档一致：", "PASS" if not mismatch and blocks else "FAIL")
    if mismatch:
        fails.append("可灌块与镜文件不一致（文档改过而 txt 没跟上，或 txt 被手改）：" + "、".join(mismatch))

    # 3 提示词锁
    code, out = run([sys.executable, str(HERE / "gate_prompt_lock.py"), "check", str(proj)])
    print("③ 提示词锁：", "PASS" if code == 0 else "FAIL")
    if code != 0:
        fails.append("提示词未落定/未核验/封存后被改\n" + out.strip())

    # 4 关键帧
    if a.require_keyframes:
        kf = proj / a.kf_dir
        found = sorted(kf.glob("kf_*.jpg")) + sorted(kf.glob("kf_*.png")) if kf.exists() else []
        need = len(pairs)
        print(f"④ 关键帧：{'PASS' if len(found) >= need else 'FAIL'}（{len(found)}/{need}）")
        if len(found) < need:
            fails.append(f"{a.kf_dir}/ 里只有 {len(found)} 张 kf_*.jpg，需要 {need} 张（每段首帧）")

    # 5 封面
    covers = proj / "covers"
    has_brief = (covers / "设计.md").exists()
    has_ratio = any((covers / f).exists() for f in ("9x16.txt", "3x4.txt", "21x9.txt"))
    print("⑤ 封面：", "PASS" if has_brief and has_ratio else "FAIL")
    if not (has_brief and has_ratio):
        fails.append("covers/ 缺 设计.md 或比例提示词")

    print()
    if fails:
        print("【不许生成】闸门拦下，问题如下：")
        for i, f in enumerate(fails, 1):
            print(f"  ✗ {i}. {f}")
        return 1
    print("【放行】五道闸全过。灌入 prompt 时必须用 sNN.txt 原文，禁止改写。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
