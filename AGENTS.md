# zyskill

- `zengyan/`：虚拟导师 skill 本体（标准 SKILL.md 格式）。项目内通过 `.devin/skills/zengyan` 软链接生效；要全局生效，就再软链接到 `~/.agents/skills/zengyan`，Claude Code 用 `~/.claude/skills/zengyan`。
- `raw/`：原始材料（聊天记录、组会转写、多轮修改稿、往届材料），已被 gitignore，不要提交。
- `distill/prompts.md`：蒸馏提示词 P1–P5；中间产物放在 `distill/out/`，人工核对后再合并进 `zengyan/`。
- rubric 条目的证据标签：[原话] / [同门] / [推测] / [待验证]。没有证据的结论不进 skill。
- 聊天记录：`raw/chat/export/微信聊天记录导出/`（三个群：G25 全组群、JS 集思项目群、MX 沐曦项目群；截图在各群的 `images/日期_<local_id>.png`）。她本人的全部发言已汇总在 `distill/out/teacher-all.md`，token 已脱敏。
- 证据编号：`Qn` 对应 `zengyan/persona/quotes.md`，`S#n` 是 G25 群的截图（分析见 `zengyan/cases/`）。skill 目录里不写同学的真名和密钥。
- 单聊和每轮的修改稿：`raw/private/`（单聊导出），`raw/reviews/rounds/`（各轮 zip 的解压结果），`raw/reviews/docx/`（.doc 经 LibreOffice 转成的 docx），同学代号对照在 `raw/reviews/code-map.md`。
- 重新抽取每轮文本和批注：`python3 distill/extract.py`（依赖 `soffice`，已通过 `brew install --cask libreoffice` 安装），输出到 `distill/out/rounds/` 和 `distill/out/comments.md`。
