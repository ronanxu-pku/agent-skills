---
name: grill-me
description: >-
  Interview the user relentlessly about a plan, architecture, experiment design,
  or feature spec until reaching shared understanding, resolving every decision
  branch one focused question at a time. Use when the user asks to be grilled,
  wants to stress-test a plan, or before executing a complex/ambiguous task.
---

# Grill Me（深度需求与方案追问）

> Reference pattern: Matt Pocock's `grill-me` workflow, adapted for cross-agent engineering and research tasks.

## 何时触发

- 用户主动要求“盘问我 / grill me / 帮我审视这个方案 / 先对齐需求再动手”。
- 任务存在明显的设计分叉、隐含假设、评估指标不清晰或架构权衡，尚未具备唯一明确的执行路径。

## 执行原则

1. **先读代码/文档，再提问**：凡是能通过只读检查当前 workspace 代码、配置或报告直接找到答案的事实，**自己先查清楚，不要拿来问用户**。
2. **一次只问 1 个核心问题（或极少数强相关问题）**：顺着决策树逐层推进，先敲定上游关键假设，再展开下游细节；不要一次性抛出 15 个问题的问卷轰炸用户。
3. **每次提问都给出推荐选项**：对每个决策点，给出你的**推荐方案 + 简短权衡理由**，让用户能快速拍板或纠偏。
4. **深挖隐含假设与边界条件**：重点追问：
   - 成功标准 / 验收指标是什么？
   - 哪些约束是硬约束，哪些可以妥协？
   - 失败路径、边界输入、兼容性或性能瓶颈如何处理？
   - 哪些内容明确不做（Non-goals）？
5. **不越权修改工作区**：追问与对齐阶段保持只读（遵守 `workspace-write-guard`），严禁在需求未对齐前擅自创建方案文档或改动代码。

## 收尾输出

当所有关键决策分支都已消除歧义后，在对话中输出一份精炼的**决策对齐摘要**：
- 目标与非目标（Goals / Non-goals）
- 已敲定的关键设计决策
- 后续拟改动的文件/模块范围（如需修改文件，列出确切路径并等待用户批准）
