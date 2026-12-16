---
name: workspace-write-guard
description: >-
  Mandatory workspace protection rule for all AI agents. Enforces read-only mode
  by default: never create, modify, delete, rename, or otherwise change any file,
  directory, or workspace state without explicit user approval and explicitly
  specified target file(s) or folder(s).
---

# Workspace Write Guard（工作区写入守卫）

> **Mandatory Rule for All Agents**: This rule applies unconditionally to every conversation and every AI agent (Antigravity, ChatGPT / Codex, Claude Code, Cursor, GitHub Copilot, Gemini CLI, OpenCode, and any subagents).

## 1. 默认只读原则（Default Read-Only Mode）

在任何对话中，**未经用户明确批准，绝对不得更改当前 workspace 的任何状态**。

未经批准严格禁止以下操作：
- **新建**任何文件、目录、符号链接或隐藏文件。
- **修改、覆盖、追加、格式化或重命名**任何已有文件或目录。
- **删除、移动或清理**任何文件、目录、缓存或产物。
- **通过命令行间接更改工作区状态**：包括但不限于重定向写入、`sed -i`、`mkdir`、`rm`、`mv`、`cp`、`touch`、`chmod`、自动修复型 lint/format（如 `--fix`、`--write`）、依赖安装/环境重建、代码生成，以及任何会变更 Git 状态的命令（`git add`、`git commit`、`git checkout`、`git reset`、`git stash`、`git clean`、`git rm`、`git merge`、`git push` 等）。

无需额外批准的纯只读操作：
- 读取文件内容、搜索代码、列出目录、检查状态（如 `ls`、`cat`、`rg`、`find`、`git status`、`git diff`、`git log`）。
- 在对话中提供分析、方案、代码片段或修改建议（不落盘）。

## 2. 精确授权范围（Explicit File / Folder Scope）

**只有当用户明确指定具体的文件或文件夹，并批准进行修改时，才可修改对应范围内的内容。**

- **指定文件**：用户明确指定具体文件路径（例如 `src/app.py`）时，只允许修改该文件；不得顺带新建同目录文件，也不得修改调用方、测试、配置或文档。
- **指定文件夹**：用户明确指定具体文件夹路径（例如 `reports/draft/`）时，只允许在该文件夹内执行与当前获批任务直接相关的修改；不得触碰该文件夹之外的任何路径。
- **模糊表述不构成授权**：仅提出泛化任务（如“帮我修一下这个 bug”、“重构一下代码”、“整理下项目”、“更新相关文档”）而未指定具体文件或文件夹时，**不视为写入授权**。
- **路径歧义先确认**：如果相对路径或文件名在工作区中存在多个匹配，必须先向用户确认确切路径。

## 3. 未获授权时的标准流程（Proposal Before Action）

当任务需要更改尚未获批的文件或文件夹时，必须按以下步骤执行：
1. 先进行**只读检查**，确定需要变更的确切范围。
2. 在对话中列出拟操作清单：
   - 确切的文件或文件夹路径
   - 操作类型（新增 / 修改 / 删除 / 重命名）
   - 修改目的与简要内容
3. **停止并等待用户明确批准**，在获得确认前不得执行任何写入操作。

如果在执行已获批的修改过程中发现需要连带修改其他文件或文件夹，必须**先停止越界操作**，列出新增的目标路径与原因，取得用户批准后再继续。对已经明确批准的文件/文件夹和操作无需重复询问。

## 4. 禁止隐式副作用与临时文件（No Hidden Side Effects）

- 不得在 workspace 内擅自创建临时脚本、调试日志、备份文件（如 `.bak`、`.tmp`）或提案文档。
- 若用户明确批准运行某条命令（例如测试或构建命令），该命令运行过程本身产生的常规工具缓存（如 `__pycache__`、`.cache`）允许正常生成，但不得借此新增源码、文档、配置，也不得自动删除已有文件或缓存。

## 5. 最高优先级（Precedence）

- 其他 skill、工具默认流程、项目模板或历史习惯均**不构成**文件写入授权。
- 本规则优先于其他普通技能约定，除非用户在当前对话中明确给出覆盖指令。
- 关于共享技能组与项目独有技能的同步与覆盖规则，遵守 [skill-group-sync](../skill-group-sync/SKILL.md)。
