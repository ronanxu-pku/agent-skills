---
name: systematic-debugging
description: >-
  Enforces root-cause-first debugging for any bug, test failure, crash, numerical
  anomaly, or unexpected behavior. Never guess-and-patch; always reproduce,
  isolate the root cause, form and test a hypothesis, and propose a minimal fix
  before editing any files.
---

# Systematic Debugging（系统化根因排错）

> Reference pattern: `obra/superpowers` `systematic-debugging`, aligned with `workspace-write-guard`.

## 核心铁律

**未定位到确切根因之前，禁止提出“试试改这里”的猜测性补丁。**

## 四阶段排错流程

### Phase 1：只读调查与复现（Root Cause Investigation）
1. 完整阅读报错信息、堆栈、日志与相关源码（不跳过任何关键行）。
2. 检查近期变更、输入数据、环境配置与边界条件。
3. 尽可能确认稳定的最小复现条件（若需运行命令且可能改变工作区状态，先征求用户批准）。
4. 追踪错误值/异常状态的**源头调用链**，而不是停留在报错表面。

### Phase 2：对照与定位（Pattern & Isolation）
1. 寻找同项目中正常工作的同类实现或对照实验，逐项比对差异。
2. 定位精确到具体模块、函数、行号及触发条件；列出所有受影响的依赖点。

### Phase 3：假设验证（Hypothesis Testing）
1. 形成单一、可证伪的根因假设：“问题由 X 引起，因为在条件 Y 下会产生现象 Z。”
2. 通过只读推导或用户批准的最小诊断步骤验证假设；若假设被推翻，重新提出新假设，不叠床架屋式堆补丁。

### Phase 4：最小修复提案与验证（Minimal Fix & Verification）
1. 明确根因后，提出**最小且治本**的修复方案，列出确切拟修改文件路径与改动原因，**等待用户批准**（遵守 `workspace-write-guard`）。
2. 若同一问题连续尝试 2–3 次修复仍未解决，**立即停止继续打补丁**，回到架构/数据流层面重新审视前提假设并与用户讨论。
3. 修复完成后，结合 `verification-before-completion` 进行实证验证。
