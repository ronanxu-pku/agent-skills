# Agent Skills（跨代理工作区技能组）

统一管理适用于 **Antigravity、ChatGPT / Codex、Claude Code、Cursor、GitHub Copilot、Gemini CLI、OpenCode** 的常驻规则与标准 Skill。使用标准 Git 维护与同步，新 workspace **一条命令**完成安装。

> 原 `gpt-skills` 历史版本已归档至 [`gpt-skills-archived`](https://github.com/ronanxu-pku/agent-skills/tree/gpt-skills-archived) 分支。

---

## 1. 新 Workspace 一条命令安装（给用户 / 给 Agent 直接执行）

### 方式 A：`git clone` 后一条命令安装（推荐）

首次在本机拉取本仓库：
```bash
git clone https://github.com/ronanxu-pku/agent-skills.git ~/agent-skills
```

之后每新建一个 workspace，只需在目标 workspace 目录执行**一条命令**：
```bash
~/agent-skills/install.sh .
```
> 也可直接传目标路径：`~/agent-skills/install.sh /path/to/new-workspace`

### 方式 B：免手动 clone，单行命令直接拉取并安装（适合全新容器/服务器）
```bash
curl -fsSL https://raw.githubusercontent.com/ronanxu-pku/agent-skills/main/scripts/bootstrap.sh \
  | bash -s -- https://github.com/ronanxu-pku/agent-skills.git
```

---

## 2. 技能分类结构

仓库内明确区分 **个人定制（`custom`）** 与 **社区开源（`community`）** 两个目录：

```text
skills/
├── custom/                                    # 你自己定义和维护的规则
│   └── workspace-write-guard/SKILL.md         # 默认只读守卫；涉及未指定相关文件必须先询问批准
└── community/                                 # 来自社区/GitHub 的通用工作流技能
    ├── grill-me/SKILL.md                      # 苏格拉底式追问，动手前对齐需求与设计边界
    ├── systematic-debugging/SKILL.md          # 根因优先排错，禁止猜测性打补丁
    ├── verification-before-completion/SKILL.md # 完成前必须实证运行，禁止口头宣称通过
    └── git-commit-skill/SKILL.md              # 阶段性提交提案，批准后再按精确清单暂存提交
```

---

## 3. Git 同步与日常更新（纯标准 Git）

- **维护与推送技能仓库**：在技能仓库中正常 `git add` / `git commit` / `git push`。
- **更新本机技能仓库**：进入 `~/agent-skills` 执行 `git pull`。
- **同步到已有 Workspace**：在目标 workspace 根目录执行：
  ```bash
  python3 .skill-group/skillctl.py update --all-skills --prune
  ```
- **只读检查（不修改任何文件）**：
  ```bash
  python3 .skill-group/skillctl.py status -v   # 查看版本、分类与漂移
  python3 .skill-group/skillctl.py verify      # 校验全部受管文件哈希
  python3 .skill-group/skillctl.py list        # 列出仓库中全部 skill
  ```

---

## 4. 安装原理与跨 Agent 落盘映射

执行 `install.sh` 后，工具会同步独立副本到目标 workspace（兼容宿主机与 Dev Container，无软链断链问题）：

| 工作区落盘路径 | 生效 Agent | 生效机制 |
| :--- | :--- | :--- |
| `AGENTS.md` | Antigravity、ChatGPT / Codex、Cursor、OpenCode、Copilot | **常驻规则**（每轮自动加载） |
| `CLAUDE.md` | Claude Code | **常驻规则**（引用 `@AGENTS.md`） |
| `GEMINI.md` | Gemini CLI、Antigravity | **常驻规则**（精简强提醒） |
| `.github/copilot-instructions.md` | GitHub Copilot | **常驻规则** |
| `.agents/skills/<name>/SKILL.md` | Antigravity、Codex、Cursor、Gemini CLI、OpenCode | **按需 Skill** |
| `.claude/skills/<name>/SKILL.md` | Claude Code | **按需 Skill** |
| `.skill-group/manifest.json` & `skillctl.py` | 本工作区锁文件与同步脚本 | 版本校验与一键更新 |

> **项目独有规则保护**：入口文件使用 `BEGIN/END AGENT-SKILLS MANAGED BLOCK` 围栏标记，写在围栏**之外**的单项目独有规则在更新时会自动保留；非受管的单项目独有 skill 同样不会被覆盖或删除。

---

## 5. 三步新增一个 Skill

1. 按来源在 `skills/custom/<skill-name>/SKILL.md` 或 `skills/community/<skill-name>/SKILL.md` 新建技能文档（含 YAML `name` / `description` 头与规则正文）。
2. 将 `<skill-name>` 加入 [group.json](./group.json) 对应分类（`custom` 或 `community`）的列表。
3. 使用标准 Git 提交并推送；在目标 workspace 运行 `~/agent-skills/install.sh .` 或 `python3 .skill-group/skillctl.py update --all-skills` 即可生效。
