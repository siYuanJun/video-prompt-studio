#!/usr/bin/env python3
"""结构自检：不判断提示词好坏，只判断包里该有的东西在不在、对不对得上。

用法：
    python3 scripts/selfcheck.py .
退出码：0 全过；1 有 FAIL。
"""

import json
import os
import re
import sys

REQUIRED = [
    "SKILL.md",
    "manifest.json",
    "README.md",
    "references/prompt-factory.md",
    "references/platform-notes.md",
    "examples/boya-30s.md",
    "evals/trigger_cases.json",
]

results = []


def check(code, ok, detail=""):
    results.append((code, bool(ok), detail))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def frontmatter(text):
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    block = text[3:end]
    meta = {}
    for line in block.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta


def main(root):
    check("C1-dir", os.path.isdir(root), root)

    missing = [p for p in REQUIRED if not os.path.exists(os.path.join(root, p))]
    check("C1-files", not missing, "missing: " + ", ".join(missing) if missing else "all present")

    skill_path = os.path.join(root, "SKILL.md")
    skill = read(skill_path) if os.path.exists(skill_path) else ""
    meta = frontmatter(skill)
    check("C2-frontmatter-name", bool(meta.get("name")), meta.get("name", ""))
    desc = meta.get("description", "")
    check("C2-description", 20 <= len(desc) <= 1024, "len=%d" % len(desc))

    refs = sorted(set(re.findall(r"`?(references/[A-Za-z0-9_./-]+\.md)`?", skill)))
    broken = [r for r in refs if not os.path.exists(os.path.join(root, r))]
    check("C3-references", not broken, "broken: " + ", ".join(broken) if broken else "%d refs ok" % len(refs))

    man_path = os.path.join(root, "manifest.json")
    man = json.loads(read(man_path)) if os.path.exists(man_path) else {}
    check("C4-manifest-name", man.get("name") == os.path.basename(os.path.abspath(root)), man.get("name", ""))
    check("C4-version", bool(re.fullmatch(r"\d+\.\d+\.\d+", str(man.get("version", "")))), str(man.get("version", "")))
    check("C4-owner", bool(man.get("owner")), str(man.get("owner", "")))

    cases_path = os.path.join(root, "evals/trigger_cases.json")
    cases = json.loads(read(cases_path)) if os.path.exists(cases_path) else {}
    check("C5-positive", len(cases.get("positive", [])) >= 3, "n=%d" % len(cases.get("positive", [])))
    check("C5-negative", len(cases.get("negative", [])) >= 3, "n=%d" % len(cases.get("negative", [])))

    # 模板占位符成对：{ 与 } 数量相等，且不出现未闭合的 {{{
    pairs_ok = skill.count("{") == skill.count("}")
    check("C6-placeholders", pairs_ok, "{%d }%d" % (skill.count("{"), skill.count("}")))

    junk = []
    for base, _, files in os.walk(root):
        for f in files:
            if f in (".DS_Store",) or f.endswith(".pyc"):
                junk.append(os.path.join(base, f))
    check("C7-junk", not junk, ", ".join(junk))

    failed = [r for r in results if not r[1]]
    for code, ok, detail in results:
        print("%s %-22s %s" % ("PASS" if ok else "FAIL", code, detail))
    print("---")
    print("结果：%d/%d 通过" % (len(results) - len(failed), len(results)))
    return 1 if failed else 0


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    sys.exit(main(target))
