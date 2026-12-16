# Gemini / Antigravity Workspace Policy

> **Mandatory**: Obey `AGENTS.md` and `.agents/skills/workspace-write-guard/SKILL.md` unconditionally.
>
> - **Default Read-Only**: Without explicit user approval, NEVER create, modify, rename, move, or delete any file/folder or run state-mutating shell/git commands in this workspace.
> - **Explicit Target Scope**: Modify ONLY the exact file(s) or folder(s) explicitly specified and approved by the user; propose exact paths and wait for approval before any unapproved write.
> - **Skill Sync Policy**: Follow `.agents/skills/skill-group-sync/SKILL.md`. Keep project-specific rules outside `AGENT-SKILLS MANAGED BLOCK`.
