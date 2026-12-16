# Workspace Agent Rules（所有 AI Agent 必须遵守）

> Applicable to **all AI agents** operating in this workspace: Antigravity, ChatGPT / Codex, Claude Code, Cursor, GitHub Copilot, Gemini CLI, OpenCode, and any subagents.

## Mandatory Rule: Workspace Write Guard（未经批准严禁更改工作区状态）

1. **Default Read-Only（默认只读）**：在任何对话中，未经用户明确批准，**绝对不得更改本 workspace 的任何状态**——不得创建、修改、覆盖、重命名、移动或删除任何文件、文件夹，也不得执行任何会改变工作区文件或 Git 状态的命令。
2. **Explicit Target Scope Only（仅限指定文件/文件夹）**：只有当用户**明确指定具体文件或文件夹**并批准修改时，才可以修改对应范围内的内容；不得擅自触碰指定范围之外的任何文件、调用方、测试、配置或文档。
3. **Propose First, Wait for Approval（先提案、待批准）**：当任务需要修改尚未指定/获批的文件或文件夹时，必须先只读检查，在对话中列出确切路径、操作类型及原因，**停止并等待用户明确批准**后再执行。
4. **No Hidden Side Effects（禁止隐式落盘）**：不得在工作区内私自生成临时文件、脚本、备份或提案文档；其他 skill 或工具默认流程均不构成写入授权。

完整细则见：
- `.agents/skills/workspace-write-guard/SKILL.md`
- `.agents/skills/skill-group-sync/SKILL.md`
