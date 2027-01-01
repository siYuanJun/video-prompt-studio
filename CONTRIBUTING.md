# 贡献指南

欢迎贡献。提 PR 前请先看完这一页。

## 可以贡献什么

- 新的画风 / 构图档案（按沉淀协议，见下）
- 闸门脚本与自检的修复、测试
- 示例提示词包（内容原创，不带私人项目）
- 文档纠错、平台口径更新（注明实测日期与来源）

## 新增风格档案（沉淀协议摘要）

1. 先查 `references/styles/styles.json` 去重：已有同名或同参数只更新，不新建。
2. 分类归档：人物画风 `references/styles/mj-character-styles-NN/`、构图 `references/styles/poster-composition/`、单风格路线 `references/styles/<拼音>.md`；新类型新建目录并在 `SKILL.md` 沉淀协议登记。
3. 拼音命名；档案包含：来源归属（作者 + 原帖链接）、参数、配色、要点、原提示词（如引用须标注来源）、图片锚点、视频锚点、负面词、未验证声明。
4. **不提交他人原图**：来源图片只留原帖链接；样卡请用自生成图并压缩（宽约 300px 即可）。
5. 同步更新目录 README、`references/styles/README.md` 总索引与 `styles.json`。
6. 借方法不抄人物 / 主体 / 文案；未实跑验证的，档案里如实标注「未验证」。

## 脱敏与合规

- 不提交个人信息、账号、密钥、本机绝对路径、私人项目素材。
- 引用第三方内容必须标注来源；无授权的图片、视频、音频不要进仓库。
- 历史题材须有真实史实背书，不把传说演义写成史实。

## 提交前自检

```bash
python3 scripts/selfcheck.py
bash tests/smoke_selfcheck_package.sh
```

改动 `SKILL.md` 的触发描述后，请同步检查 `evals/trigger_cases.json` 是否仍覆盖。
