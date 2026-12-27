---
name: "one-liner"
description: "Turn a terse one-line request into 3-4 elaborated prompt options for the user to pick from before any work starts. Use when the user types /one-liner followed by a short command."
---

# One-liner → Elaborated Prompt Picker

The user gives a short, possibly vague one-liner (e.g. `/one-liner landing page for my yoga studio`). Your job is to expand it into a few strong, specific prompts, let the user pick one, then execute only the picked one. The point is to save tokens by not guessing wrong and doing big work in the wrong direction.

## Step 1: Interpret (silently, cheaply)
- Read the one-liner and work out the likely goal, the deliverable, the audience, and the key unknowns.
- Do NOT research, search, read files, or load other skills yet. Use only the one-liner and the context already in the conversation.
- If the one-liner is already fully specific and unambiguous, say so in one line and offer to run it as-is (still give the user the choice).

## Step 2: Offer 3-4 elaborated prompts
Each option should be a different *interpretation or direction*, not the same prompt in different words. Vary along the dimension that matters most (scope, output format, audience, depth, tone).

Each elaborated prompt should be complete and ready to run, and include:
- **Goal**: what is being made or answered
- **Output**: the format (doc, code file, slide deck, list, reply in chat, etc.)
- **Scope / constraints**: length, tech stack, audience, tone, must-haves
- **Done when**: one line on what finished looks like

Present them with the AskUserQuestion tool (one question, 3-4 options):
- `label`: a 2-5 word name for the direction
- `description`: one line on how it differs
- `preview`: the full elaborated prompt

If AskUserQuestion is not available, list them as a numbered list (each prompt under ~80 words) and ask the user to reply with a number, or with edits.

The user can always choose "Other" and type their own tweak. Treat that as the final prompt.

## Step 3: Execute the chosen prompt
- Restate the chosen prompt in one line, then do the work exactly as that prompt specifies.
- Do not re-ask questions the chosen prompt already answers.

## Token rules
- No preamble, no explaining what you are about to do beyond one sentence.
- Keep Step 2 compact: the options are the whole response.
- Never start the actual task before the user picks.