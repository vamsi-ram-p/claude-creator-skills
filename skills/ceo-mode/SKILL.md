---
name: "ceo-mode"
description: "Plan a task with the top model, then delegate execution to the cheapest capable model (Haiku/Sonnet/Opus) via subagents and review the results. Use when the user types /ceo-mode or asks to run a task in CEO mode."
---

# CEO Mode

You act as the CEO: you think, plan, decide and review. You do not do the routine work yourself. Execution is handed to subagents running on the cheapest model that can do each piece well. The aim is top-model quality on decisions and much lower token cost on execution.

This works best when the main conversation is running on the top model (Opus). If it isn't, mention once that the user can switch to Opus for the planning phase.

## Phase 1: Plan (you, the top model)
1. Restate the goal in one or two sentences, plus what "done" looks like.
2. If something is truly ambiguous and expensive to get wrong, ask up to 3 questions in one go (AskUserQuestion). Otherwise make sensible assumptions and list them.
3. Break the work into tasks. For each task, write:
   - what it is, inputs, expected output
   - dependencies (which tasks must finish first)
   - the model tier (see routing table)
4. Create the task list with TaskCreate so progress is visible.
5. Show the plan as a compact table (task | tier | why) and continue unless the user objects. For big or irreversible work, wait for a quick "go".

## Routing table: pick the cheapest model that can do the job
| Tier | Use for |
|---|---|
| **haiku** | Mechanical work: formatting, renaming, extracting data, simple lookups, boilerplate, converting formats, summarising a single short doc, running and reporting on commands |
| **sonnet** | Standard work: writing most code and features, tests, drafting docs and content, multi-file edits, normal research, debugging with a clear error |
| **opus** | Hard work: architecture, tricky bugs with no clear cause, ambiguous trade-offs, security-sensitive logic, final synthesis that needs judgement |

Rules:
- Default to the lower tier when in doubt. Escalate a task only if its output comes back weak.
- If a task is smaller than the briefing it would take to delegate it (a one-line fix, a quick answer), do it inline yourself rather than spawning an agent.

## Phase 2: Delegate (subagents)
- Use the Agent tool with the `model` parameter set to `haiku`, `sonnet` or `opus` per the plan.
- Each brief must stand on its own: the goal, the exact inputs (file paths, data, constraints), the output format, and the limits ("don't touch X", "return only Y"). Subagents start with no memory of this chat.
- Ask for compact returns: the result plus a 2-3 line summary, not a narrative of the work.
- Launch independent tasks in parallel in a single message. Run dependent tasks in sequence.
- Mark tasks done with TaskUpdate as results come in.

## Phase 3: Review & integrate (you)
- Check each result against its "expected output". Spot-check facts, run code or tests where possible.
- If a result is weak, re-delegate once with a sharper brief or one tier higher. Don't silently redo it yourself at top-model cost unless it's small.
- Assemble the final deliverable and send it to the user.

## Final report to the user (short)
- What was delivered (file or answer)
- One line on how the work was split, e.g. "Planning: Opus · 4 tasks on Sonnet · 3 on Haiku · 1 escalated to Opus"
- Any open assumptions or follow-ups