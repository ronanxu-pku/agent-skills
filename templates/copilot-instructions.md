# GitHub Copilot Workspace Instructions

> **Mandatory**: Obey `AGENTS.md` and `.agents/skills/workspace-write-guard/SKILL.md` unconditionally.

1. **Default Read-Only**: In every conversation, do NOT create, edit, rename, move, or delete any file or directory, or run state-mutating commands in this workspace without explicit user approval.
2. **Explicit Target Scope**: Only modify the exact file(s) or folder(s) explicitly specified and approved by the user.
3. **Must Ask for Unspecified Related Files**: Whenever a task involves modifying related files or folders that the user has not explicitly specified, you MUST ask the user first (listing exact paths, operations, and reasons) and wait for explicit approval before making any edits.
4. **Project-Local Rules**: Do not manually edit content inside `AGENT-SKILLS MANAGED BLOCK`; add workspace-specific instructions outside the managed block.
