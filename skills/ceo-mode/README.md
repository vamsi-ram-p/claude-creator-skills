# Ceo Mode

Plan a task with the top model, then delegate execution to the cheapest capable model (Haiku/Sonnet/Opus) via subagents and review the results. Use when the user types /ceo-mode or asks to run a task in CEO mode.

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/ceo-mode.skill`](../../dist/ceo-mode.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/ceo-mode` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/ceo-mode ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\ceo-mode $env:USERPROFILE\.claude\skills\`

## Related skills

[`one-liner`](../one-liner/README.md), [`video-grab`](../video-grab/README.md)

## How to use

Type `/ceo-mode` followed by what you want, for example:

```
/ceo-mode build a price tracker for my PC parts list
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Phase 1: Plan (you, the top model)**: 1. Restate the goal in one or two sentences, plus what "done" looks like.
- **Routing table: pick the cheapest model that can do the job**: Rules:
- **Phase 2: Delegate (subagents)**: Use the Agent tool with the model parameter set to haiku, sonnet or opus per the plan.
- **Phase 3: Review & integrate (you)**: Check each result against its "expected output". Spot-check facts, run code or tests where possible.
- **Final report to the user (short)**: What was delivered (file or answer)

## What it needs

- Nothing extra: ceo-mode works best when the chat is set to Opus

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
