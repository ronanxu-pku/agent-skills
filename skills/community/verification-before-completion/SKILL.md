---
name: verification-before-completion
description: >-
  Requires running fresh verification commands and observing actual output before
  claiming any fix, feature, refactor, or check is complete, passing, or working.
  Prevents unverified assumptions and overclaiming.
---

# Verification Before Completion（完成前强制实证）

> Reference pattern: `obra/superpowers` `verification-before-completion`.

## 核心铁律

**没有在当前最新状态下实际运行并亲眼看到通过证据之前，禁止宣称“已修复 / 已通过 / 已完成”。**

## 强制检查步骤

在给出完成结论、提交提案或汇报成功前，必须完成以下核对：

1. **明确验证命令**：确定能够直接证明本次改动生效的命令（测试、构建、类型检查、脚本运行、校验命令等）。
2. **在最新改动后重新运行**：任何文件修改之后的旧运行结果均作废，必须重新执行验证（若命令会产生副作用，先确认已获用户批准）。
3. **读取完整输出与退出码**：不仅看最后一行，检查是否存在被吞掉的 warning、跳过的用例或非零退出码。
4. **基于事实汇报**：
   - 如实说明**执行了哪些验证命令**及**观察到的真实结果**；
   - 如实列出**未覆盖或无法验证的部分**（例如缺少 GPU/数据、未运行长耗时评测、未测试某些平台）；
   - 若验证失败，直接报告失败原因与日志片段，绝不粉饰或猜测“应该没问题”。

## 禁用表述（缺乏直接证据时）

- “应该已经修好了 / 理论上可以通过”
- “代码看起来没问题，任务已完成”
- 用“刚才改之前跑过”代替改动后的重新验证
