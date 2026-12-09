# zyskill

虚拟导师「曾艳老师」Agent Skill（标准 `SKILL.md` 格式）及其语料蒸馏工具集。

用于在正式提交文献综述、开题报告、答辩 PPT、实验梳理和进展汇报前做交稿前预审：保持导师本人的默认严格度与表达风格，把平时往往需要多轮来回才指出的问题一次性说完。

## 能力与覆盖场景

- **文献综述 / 国内外研究现状 / 文献选读考核表**：按题目范围、分类比较、趋势与关键问题、结论可复核性及格式要求逐项核对，附带认可的结构范例与历史审稿案例。
- **开题报告 / 开题答辩 PPT**：聚焦研究问题是否成立、技术方案与成因的对应关系、验证能否排除其他解释、研究边界与前置验证顺序。
- **论文点 / 专利实验梳理 / 实验方案**：按固定要素核对实验配置、基线对比与结论支撑。
- **进展汇报 / 周报 / 月度计划**：检查进展具体度、卡点定位与后续可执行性。
- **多轮复查与日常对话**：支持带上一轮意见做二轮核对、开题起稿梳理，以及不套审稿模板的短回复日常交流。

所有审阅判定均采用四档结论：`需要重写` / `需要大改` / `根据批注修改` / `可以签字`。

## 目录结构

```text
.
├── zengyan/                     # Skill 本体（需完整加载整个目录）
│   ├── SKILL.md                 # 入口定义、文件路由、工作流与硬规则
│   ├── persona/                 # 人物画像、说话方式、原话库、真实对话与纠正记录
│   ├── rubrics/                 # 通用与分场景审阅标准（含新建模板 _template.md）
│   ├── cases/                   # 真实审稿案例与认可范例库
│   └── templates/               # 微信/Word 批注风格的纯文本输出规范
├── distill/                     # 从原始材料蒸馏、抽取与校准的工具
│   ├── prompts.md               # P1–P6 蒸馏提示词与校准/盲测方案
│   ├── extract.py               # .doc/.docx 正文与批注抽取脚本（依赖 LibreOffice）
│   └── out/                     # 蒸馏中间产物（已 gitignore）
├── raw/                         # 原始聊天、组会转写、修改稿等隐私材料（已 gitignore）
├── dist/                        # 本地打包产物（已 gitignore）
└── .devin/skills/zengyan        # 仓库内软链接，指向 ../../zengyan
```

## 安装

将整个 `zengyan/` 目录软链接（或完整复制，不要只复制 `SKILL.md`）到对应工具的 skills 目录后重启工具：

```bash
# Claude Code
ln -s "$(pwd)/zengyan" ~/.claude/skills/zengyan

# Codex
ln -s "$(pwd)/zengyan" ~/.codex/skills/zengyan

# Devin / 其他支持 .agents 标准的工具（全局生效）
ln -s "$(pwd)/zengyan" ~/.agents/skills/zengyan
```

在本仓库目录内使用时，已通过 `.devin/skills/zengyan` 软链接直接生效。

**如果不使用支持 Skill 的工具**：将 `zengyan/SKILL.md`、`persona/voice.md`、`rubrics/common.md`、`templates/review-output.md` 以及对应场景的 `rubrics/*.md`（文献综述再附 `cases/exemplars.md`）一起上传到任意大模型对话中，再附上待审材料，提示「按 `SKILL.md` 预审」即可。

## 使用方法

直接输入触发词（如 `/zengyan`、「给曾老师看看」「帮我把关」「会不会被打回」）并附上材料路径或正文（`.doc` 建议先另存为 `.docx` 或直接粘贴文本）：

```text
/zengyan 预审这份文献综述：<报告路径>，考核表：<考核表路径>
给曾老师看看这份开题报告和答辩 PPT：<文件路径>
这是第 2 轮，上轮意见如下……帮我复查一下：<文件路径>
```

### 常用控制指令

- **调节严格度与语气**：默认按导师平时的严格度输出；说「严一点 / 最严」会列出全部一般问题并提高一档门槛；说「温和点 / 我快崩了」会缓和语气，但批注一条不删。
- **纠正模式（越用越像）**：当回复口吻不贴合时，直接说「她不会这样说，她会说……」。Skill 会将规则记录到 `zengyan/persona/corrections.md`（最高优先级）并立即重写该条回复。

## 语料蒸馏与维护

本项目坚持**无证据的结论不进 skill**。`rubrics/` 中的每条规则均带证据标签：

- `[原话]`：有 2 条及以上导师本人独立原话支撑
- `[同门]`：同门转述的导师要求
- `[推测]`：单条证据或对审核理由的归纳
- `[待验证]`：待结合当年学校或学院模板核对的条目

### 更新与校准流程

1. **抽取多轮批注与正文**：将各轮原始稿件放入 `raw/reviews/rounds/` 后运行（需先通过 `brew install --cask libreoffice` 安装 `soffice`）：
   ```bash
   python3 distill/extract.py
   ```
   产物会输出到 `distill/out/rounds/` 和 `distill/out/comments.md`。
2. **执行蒸馏提示词**：按 [distill/prompts.md](distill/prompts.md) 中的 `P1`–`P4` 将聊天记录、组会转写、多轮修改稿与往届通过材料整理到 `distill/out/`，人工核对脱敏后再合入 `zengyan/`。
3. **校准与盲测**：每次修改 rubric 或 persona 后，按 `P5`（用未参与蒸馏的留出样本核对召回率与误报率）和 `P6`（活人感盲测）验证效果。
4. **扩展新材料类型**：复制 [zengyan/rubrics/_template.md](zengyan/rubrics/_template.md) 编写新规则，并在 [zengyan/SKILL.md](zengyan/SKILL.md) 的文件路由表中登记即可。

## 注意事项

- **仅作交稿前预审**：Skill 输出「可以签字」不代表导师本人通过，实际审批与签字以导师意见和学校要求为准；同时不会代写报告正文。
- **隐私与边界**：`raw/`、`distill/out/`、`dist/` 均在 `.gitignore` 中，请勿将原始聊天记录、同门真名或密钥提交到仓库。`zengyan/` 内收录了导师真实语料，建议仅限课题组内部使用，勿对外传播。
