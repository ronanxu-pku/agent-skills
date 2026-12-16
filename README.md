# Agent Skills Group（跨代理工作区技能组）

统一管理适用于多个 AI Coding Agent 的常驻规则与标准 Skill，支持一键同步、下载、更新、校验并应用到任意后续 workspace（兼容宿主机与 Dev Container，采用独立副本 + 版本锁文件机制，无断链风险）。

## 1. 兼容的 AI Agent 与落盘映射

执行 `skillctl.py apply` 后，会在目标 workspace 中生成如下受管文件：

| 目标路径 | 生效 Agent | 作用机制 |
| :--- | :--- | :--- |
| `AGENTS.md` | Antigravity、ChatGPT / Codex、Cursor、OpenCode、Windsurf、Copilot | 常驻规则（每轮对话自动加载） |
| `CLAUDE.md` | Claude Code | 常驻规则（含 `@AGENTS.md` 引用与显式规则摘要） |
| `GEMINI.md` | Gemini CLI、Antigravity | 常驻规则（精简强提醒，指向 `AGENTS.md` 与技能） |
| `.github/copilot-instructions.md` | GitHub Copilot | 常驻规则 |
| `.agents/skills/<name>/SKILL.md` | Antigravity、ChatGPT / Codex、Cursor、Gemini CLI、OpenCode | 标准 Agent Skills |
| `.claude/skills/<name>/SKILL.md` | Claude Code | Claude Code Skills |
| `.skill-group/skillctl.py` | 本工作区自包含同步工具 | 随时执行 `status` / `update` / `verify` |
| `.skill-group/manifest.json` | 版本锁文件 | 记录来源仓库、提交哈希、受管技能与文件 SHA-256 |

> **为什么同时配置常驻规则和 `SKILL.md`？**  
> Antigravity、Claude Code、Codex 对 `SKILL.md` 均采用按需加载（Progressive Disclosure）。将核心禁令同时写入 `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` 可确保**任意新对话第一轮就无条件加载并服从规则**，再配合 `SKILL.md` 提供完整细则。

## 2. 当前包含的 Skills

- **`workspace-write-guard`**：默认只读守卫——未经用户明确批准且明确指定文件或文件夹，严禁任何 Agent 创建、修改、删除、重命名文件/文件夹或执行会改变工作区/Git 状态的命令。
- **`skill-group-sync`**：规范共享技能组与项目独有规则的边界、冲突优先级与安全同步流程。

## 3. 推送到你自己的 GitHub 仓库（首次发布）

```bash
cd /workspace/.skill-group/repo
git remote add origin https://github.com/<你的用户名>/agent-skills.git
git push -u origin main
```

推送完成后，将当前 workspace 的同步源切换到你的 GitHub 仓库：

```bash
cd /workspace
python3 .skill-group/skillctl.py set-source https://github.com/<你的用户名>/agent-skills.git
python3 .skill-group/skillctl.py status
```

## 4. 在其他新 Workspace 中一键下载并应用

### 方式 A：通过 GitHub 一行命令安装（推荐，适用于任意机器 / Dev Container）

```bash
curl -fsSL https://raw.githubusercontent.com/<你的用户名>/agent-skills/main/scripts/bootstrap.sh \
  | bash -s -- https://github.com/<你的用户名>/agent-skills.git
```

### 方式 B：从本地已克隆的仓库直接应用

```bash
python3 /path/to/agent-skills/scripts/skillctl.py apply /path/to/new-workspace
```

## 5. 日常同步、更新与校验

在任意已应用本技能组的 workspace 根目录运行：

```bash
# 查看当前同步版本与本地漂移（只读）
python3 .skill-group/skillctl.py status

# 校验所有代理适配文件哈希一致性（只读）
python3 .skill-group/skillctl.py verify

# 预览上游更新将改动的文件（只读 dry-run）
python3 .skill-group/skillctl.py update --all-skills --dry-run

# 拉取上游最新版本并同步到当前 workspace（包含新增 skill）
python3 .skill-group/skillctl.py update --all-skills --prune
```

## 6. 后续扩展新 Skill & 项目独有规则

### 新增共享 Skill（所有 workspace 复用）
1. 在本仓库 `skills/<new-skill-name>/SKILL.md` 中新增技能文档。
2. 将 `<new-skill-name>` 加入 `group.json` 的 `"skills"` 数组，并按需更新 `templates/` 中的常驻规则摘要。
3. 提交并推送到 GitHub 后，在各目标 workspace 执行 `python3 .skill-group/skillctl.py update --all-skills`。

### 单个 Workspace 的项目独有规则（更新时自动保留）
- **常驻规则**：写在 `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` 中 `<!-- END AGENT-SKILLS MANAGED BLOCK -->` **之外**，同步更新只会替换受管标记块内部内容，绝不覆盖你的项目独有规则。
- **独有 Skill**：放在 `.agents/skills/project-<name>/` 或 `.claude/skills/project-<name>/`，由于不在 `manifest.json` 受管列表中，更新与 `--prune` 均不会动它。
