# GitHub Copilot Workspace Instructions

> **Mandatory**: Obey `AGENTS.md` and `.agents/skills/workspace-write-guard/SKILL.md` unconditionally.

1. **Default Read-Only**: In every conversation, do NOT create, edit, rename, move, or delete any file or directory, or run state-mutating commands in this workspace without explicit user approval.
2. **Explicit Target Scope**: Only modify the exact file(s) or folder(s) explicitly specified and approved by the user. Never modify files outside the approved scope without listing them and obtaining approval first.
3. **Skill Sync**: Do not manually edit content inside `AGENT-SKILLS MANAGED BLOCK`; add workspace-specific instructions outside the managed block.
