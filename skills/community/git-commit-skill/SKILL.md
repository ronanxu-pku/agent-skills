---
name: git-commit-skill
description: >-
  Proposes a structured Git commit plan at milestones and only stages, commits,
  or pushes after explicit user review and approval of the exact file scope and
  commit message.
---

# Git Commit Skill（阶段性审阅与受控提交）

> Reference pattern: `ronanxu-pku/gpt-skills` `git-commit-skill`, aligned with `workspace-write-guard`.

## 1. 默认权限

- Agent **不得擅自执行** `git add`、`git commit`、`git push`、`git reset`、`git checkout` 或任何修改 Git 状态的命令。
- 获准修改文件**不等于**获准暂存、提交或推送。
- 只读检查（`git status`、`git diff`、`git log`、`git show`）无需额外批准；不得擅自改动与当前任务无关的已有暂存区内容。

## 2. 阶段性提交提案（Milestone Proposal）

当一个可独立验收的工作阶段完成、需要提交时，在对话中直接给出完整提案（不在工作区新建提案文档）：
- **拟提交的确切文件清单**（标明新增 / 修改 / 删除 / 重命名）
- **主要改动及其目的**
- **已完成的验证及未验证项**
- **完整提交信息**（标题 + 正文；无正文时明确说明）

提交标题推荐采用 Conventional Commits 风格：
```text
<type>: <简明中文描述>
```
常见类型：`feat`、`fix`、`docs`、`refactor`、`test`、`chore`（技术专有名词可保留英文）。

## 3. 审阅与执行

1. 只有在用户审阅并明确批准文件清单与提交信息后，才执行暂存与提交。
2. 审阅后若文件内容、范围或提交信息发生实质变更，必须重新展示差异并再次确认。
3. **只暂存明确列出的文件**：使用 `git add <file1> <file2> ...`，严禁使用 `git add .` 或 `git add -A` 误带无关文件或大文件。
4. 推送（`git push`）需单独授权或已明确包含在本次批准中；严禁擅自强制推送（`--force`）或改写远程历史。
5. 完成后如实报告提交哈希（commit SHA）、实际提交文件与结果；失败时如实汇报。
