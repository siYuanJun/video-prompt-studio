#!/usr/bin/env bash
# 冒烟测试：selfcheck_package.py 必须能放过合规包、拦住不合规包。
# 用法：bash tests/smoke_selfcheck_package.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/good/prompts" "$TMP/bad/prompts" "$TMP/mixed/prompts" "$TMP/toolong/prompts"

cat > "$TMP/good/prompts/s01.txt" <<'EOF'
时长 5 秒。21:9 超宽电影构图。场景：岸边。人物：一人。动作：走。镜头：推。光影：逆光。转场：硬切。风格：半写实电影卡通质感，film grain。声音：对白——他说：“不必等我。”环境音——风。音效节点——第2秒一声。负面：低清，模糊，文字，水印。
EOF

cp "$TMP/good/prompts/s01.txt" "$TMP/bad/prompts/s01.txt"
cat > "$TMP/bad/prompts/s02.txt" <<'EOF'
时长 5 秒。场景：岸边。人物：一人。动作：走。镜头：推。光影：逆光。转场：硬切。风格：半写实电影卡通质感。声音：对白——她说：“这一句话明显超过了十二个字的硬上限所以要报错。”环境音——风。音效节点——无。负面：低清，卡通，动漫，插画。
EOF

# 多段、按内容定段长（6/9/8s）的合规包；首行时长必须被逐段读出来
for spec in "s01:6:收尾停在岸边" "s02:9:承接上一段继续走" "s03:8:收尾停在远山"; do
  n="${spec%%:*}"; rest="${spec#*:}"; d="${rest%%:*}"; move="${rest#*:}"
  sed -e "s/时长 5 秒。/时长 $d 秒。/" -e "s/动作：走。/动作：走，${move}。/" "$TMP/good/prompts/s01.txt" > "$TMP/mixed/prompts/$n.txt"
done
# 超过 所选模型 15s 上限 → 必须报错
sed "s/时长 5 秒。/时长 20 秒。/" "$TMP/good/prompts/s01.txt" > "$TMP/toolong/prompts/s01.txt"

python3 "$ROOT/scripts/selfcheck_package.py" "$TMP/good" >/dev/null 2>&1
good_rc=$?
python3 "$ROOT/scripts/selfcheck_package.py" "$TMP/bad" >/dev/null 2>&1
bad_rc=$?
python3 "$ROOT/scripts/selfcheck_package.py" "$TMP/mixed" --min-duration 5 --max-duration 15 --json > "$TMP/mixed.json" 2>&1
mixed_rc=$?
python3 "$ROOT/scripts/selfcheck_package.py" "$TMP/toolong" --min-duration 5 --max-duration 15 >/dev/null 2>&1
toolong_rc=$?
python3 - "$TMP/mixed.json" "$mixed_rc" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
rc = int(sys.argv[2])
assert rc == 0, f"mixed rc={rc}"
assert d["shot_durations"] == [6.0, 9.0, 8.0], d["shot_durations"]
assert d["total_sec"] == 23.0, d["total_sec"]
assert d["shot_duration_sec"] == "mixed", d["shot_duration_sec"]
assert d["ok"] is True, d["errors"]
print("PASS 分段时长：6/9/8s 读出，合计 23s")
PY
mixed_json_rc=$?

if [ "$good_rc" -eq 0 ] && [ "$bad_rc" -ne 0 ] && [ "$mixed_rc" -eq 0 ] && [ "$mixed_json_rc" -eq 0 ] && [ "$toolong_rc" -ne 0 ]; then
  echo "PASS 冒烟：合规包 rc=0；坏包 rc=${bad_rc}；变段长包 rc=0；超 15s 包 rc=${toolong_rc}（被拦下）"
  exit 0
fi
echo "FAIL 冒烟：good=$good_rc bad=${bad_rc} mixed=${mixed_rc} mixed_json=${mixed_json_rc} toolong=${toolong_rc}"
exit 1
