@AGENTS.md

# Claude Code Workspace Policy

> **Mandatory**: Follow all rules in `AGENTS.md` and `.claude/skills/workspace-write-guard/SKILL.md`.
>
> - **Default Read-Only**: Never create, edit, rename, move, or delete any file or directory, or run state-mutating shell/git commands in this workspace without explicit user approval.
> - **Explicit Target Scope**: Only modify the exact file(s) or folder(s) explicitly specified and approved by the user. If additional files need changes, list them and wait for approval first.
> - **Skill Sync Policy**: Follow `.claude/skills/skill-group-sync/SKILL.md`. Do not edit content inside `AGENT-SKILLS MANAGED BLOCK` directly; place project-specific Claude instructions outside the managed block.
