# Gemini / Antigravity Workspace Policy

> **Mandatory**: Obey `AGENTS.md` and `.agents/skills/workspace-write-guard/SKILL.md` unconditionally.
>
> - **Default Read-Only**: Without explicit user approval, NEVER create, modify, rename, move, or delete any file/folder or run state-mutating shell/git commands in this workspace.
> - **Explicit Target Scope & Must Ask**: Modify ONLY the exact file(s) or folder(s) explicitly specified and approved by the user. Whenever a task involves modifying any unspecified related file or folder, you MUST proactively ask the user with exact paths and reasons and wait for explicit approval before editing.
> - **Project-Local Rules**: Keep workspace-specific rules outside `AGENT-SKILLS MANAGED BLOCK`.
