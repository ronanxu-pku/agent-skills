---
name: skill-group-sync
description: >-
  Governs how shared agent-skills are synced, updated, verified, and extended
  across workspaces, and defines precedence between shared skills and
  project-local customizations.
---

# Skill Group Sync（共享技能组同步与覆盖规范）

## 1. 共享源与工作区副本

- 本技能组由独立 Git 仓库统一维护（称为共享源），各 workspace 通过 `skillctl.py` 同步独立副本并记录在 `.skill-group/manifest.json`。
- **禁止直接篡改受管区域**：工作区入口文件（`AGENTS.md`、`CLAUDE.md`、`GEMINI.md`、`.github/copilot-instructions.md`）中的 `AGENT-SKILLS MANAGED BLOCK` 区块，以及 `.skill-group/manifest.json` 记录的受管技能目录，只应通过更新共享源再执行同步来变更，不在单个工作区内直接手改受管区块。
- **项目独有规则分开存放**：
  - 如需为单个 workspace 增加独有常驻规则，应写在入口文件的 `AGENT-SKILLS MANAGED BLOCK` 区块**之外**（同步更新时会自动保留）。
  - 如需为单个 workspace 增加独有 skill，应使用不与共享技能重名的独立目录名（例如 `project-<name>`），同步工具不会覆盖或删除非受管技能。

## 2. 冲突优先级（Precedence）

在系统与开发者指令允许的范围内：
1. **用户当前对话中的明确指令**优先级最高。
2. **安全守卫原则**：除非用户明确批准并指定范围，否则任何规则都不得弱化 `workspace-write-guard` 的只读默认限制。
3. **项目独有规则**与共享技能的普通工作流约定冲突时，默认以项目独有规则为准，未被覆盖的共享规则继续有效。

## 3. 同步、更新与验证（仍受写入守卫约束）

执行任何会修改工作区文件的同步/更新操作（如 `apply`、`update`、`set-source`）前，**必须遵守 `workspace-write-guard`**，先取得用户明确批准。

常用只读检查命令（无需额外批准）：
- 查看同步状态与本地漂移：`python3 .skill-group/skillctl.py status`
- 校验所有代理适配文件一致性：`python3 .skill-group/skillctl.py verify`

需用户批准后执行的变更命令：
- 从共享源拉取并更新当前 workspace：`python3 .skill-group/skillctl.py update`
- 预览更新影响（只读 dry-run）：`python3 .skill-group/skillctl.py update --dry-run`
- 切换共享源地址：`python3 .skill-group/skillctl.py set-source <git-url-or-path>`

## 4. 如实报告同步范围

- 更新共享源仓库后，必须如实说明哪些 workspace 已实际同步、哪些其他机器或 workspace 尚未同步，不得声称其他 workspace 已自动生效。
- 修改共享源不等于获得 `git add` / `git commit` / `git push` 的自动授权；提交与推送必须另行确认。
