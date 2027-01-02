---
name: empirical-research
description: 2027 Agent 三大基础指令 03/03（做实证）：让 AI 在动手前先过三关（合原则 → 拉动指标 → 最小实测），前期人机共审反哺规则，最终通过“藏起 5 个真实旧决策做新 Agent 盲测（5/5 全对）”判定是否可以正式放权。
---

# `/empirical-research` — 先拿证据再决定干不干

> **核心理念**：普通 AI 听到脑子一热想加功能只会顺着喊“好主意这就写”；装上本指令后，它会先拿原则和目标审一遍、跑最小样本拿真实证据，再劝你该干还是该停。

## 从「一直盯着」到「放心放权」的三步闭环

### 第一步：任何新点子先过三关（Three-Gate Evidence Filter）
不管新需求是用户提的还是 Agent 自己想到的，动工前必须依次通过：
1. **第一关 · 合原则？**：逐条对照 `/design-principles`，是否违背 5 条硬原则或切斯特顿的栅栏？
2. **第二关 · 拉动指标？**：对照 `/project-goals`，能否明确拉动北极星总分或某条未达标的子模块红线？
3. **第三关 · 最小实测**：设计最小成本、最小样本的验证实验，跑出真实数据，带着证据与推荐交给用户拍板。

### 第二步：前期人必须在环里（Stay in the Loop）
- 绝不是写完三份文件就躺平放权。
- 前期遇到模糊分叉时，Agent 主动携带三关证据向用户确认；**用户每次纠偏，Agent 必须顺手把新边界补写进 `DESIGN_PRINCIPLES.md` 和 `PROJECT_GOALS.json`**，让规则越跑越准。

### 第三步：终极放权考题 — 5 题历史决策盲测（Blind Eval）
- 从历史记录中挑选 **5 个真实发生过的关键拍板案例**，把你的最终决定藏起来，写入 `evals/blind_eval_cases.json`。
- 新开一个干净 Agent（不给历史聊天，**只给它看 `/design-principles` 和 `/project-goals` 两份文件**），让它独立作答这 5 道题。
- 用确定性脚本计分：
  ```bash
  python3 scripts/muse_ops.py blind-eval --cases evals/blind_eval_cases.json --answers evals/candidate_answers.json
  ```
- **判定标准**：
  - **`5 / 5` 全对（`AUTHORIZED`）**：恭喜，这一类边界清晰的常规决策可以正式放权给 Agent 推进（L3 硬审批门仍永不取消）。
  - **`< 5 / 5`（`STAY_IN_LOOP`）**：把答错的题目直接定位为规则缺口，修进原则与目标文件后重考，绝不盲目放权。

## 一键启动 Prompt（直接发给 Agent）
```text
新开一个干净的 Agent，把我过去 5 次真实拍板藏起来，只让它看 DESIGN_PRINCIPLES.md 和 PROJECT_GOALS.json 替我做决定。把答错的地方标出来，修进原则和目标里，再沉淀进 /empirical-research 并用 muse_ops.py blind-eval 计分。
```
