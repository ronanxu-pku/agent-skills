@AGENTS.md

# Claude Code Workspace Policy

> **Mandatory**: Follow all rules in `AGENTS.md` and `.claude/skills/workspace-write-guard/SKILL.md`.
>
> - **Default Read-Only**: Never create, edit, rename, move, or delete any file or directory, or run state-mutating shell/git commands in this workspace without explicit user approval.
> - **Explicit Target Scope**: Only modify the exact file(s) or folder(s) explicitly specified and approved by the user.
> - **Must Ask Before Touching Unspecified Files**: Whenever a task involves modifying related files or folders that the user did not explicitly specify, you MUST ask the user first (listing exact paths, operations, and reasons) and wait for explicit approval before editing.
> - **Project-Local Rules**: Do not edit content inside `AGENT-SKILLS MANAGED BLOCK` directly; place workspace-specific Claude instructions outside the managed block.
