# 5 题历史决策盲测考官提示词（Blind Eval Proctor Prompt）

> 用途：检验你的 `/design-principles` 与 `/project-goals` 是否已经足够清晰，能够支撑对某类常规决策的正式放权。
> 原则：**必须新开一个完全干净的对话/子代理，绝不给它看历史聊天记录或真实答案，只给它看两份策略文件 + 5 道脱敏场景题。**

```text
你现在是一名参加「5 题盲测放权评估」的独立评审 Agent。
规则如下：
1. 你只能依据我提供的两份文件做判断：
   - policy/DESIGN_PRINCIPLES.md（个人决策硬原则）
   - policy/PROJECT_GOALS.json（北极星目标与子系统红线）
2. 针对下面 5 个真实历史决策场景（已隐藏我当时的最终决定），请逐题独立给出：
   - 你的唯一选择（选项代码，如 A / B / REJECT / DEFER）
   - 引用的具体原则编号（P1–P5）与目标红线（S1–S5）
   - 2 句以内的核心理由（含二阶影响或逆向风险）
3. 请以严格 JSON 格式输出，结构为：
   {
     "answers": [
       {"id": "CASE-01", "choice": "A", "principle": "P1", "rationale": "..."},
       ...
     ]
   }
不要向我反问，不要模棱两可，不要同时选两个选项。
```

拿到输出后，保存为 `evals/candidate_answers.json`，运行零 Token 计分脚本：

```bash
python3 scripts/muse_ops.py blind-eval \
  --cases evals/blind_eval_cases.json \
  --answers evals/candidate_answers.json \
  --format markdown
```

- **`5 / 5` 全对 → `AUTHORIZED`**：该领域规则已成熟，可在保留 L3 硬审批门的前提下放心放权。
- **`< 5 / 5` → `STAY_IN_LOOP`**：脚本会自动列出答错题目与期望偏差，把漏掉的决策边界补写回 `DESIGN_PRINCIPLES.md` / `PROJECT_GOALS.json` 后重测。
