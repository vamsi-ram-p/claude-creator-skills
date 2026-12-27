# One Liner

Turn a terse one-line request into 3-4 elaborated prompt options for the user to pick from before any work starts. Use when the user types /one-liner followed by a short command.

## Install

**Claude app (claude.ai, desktop or phone):** download [`dist/one-liner.skill`](../../dist/one-liner.skill), then add it in Claude's skills settings (Settings → Capabilities → Skills, or the Plugins page). Type `/one-liner` in any chat to use it.

**Claude Code:** copy this folder into your skills folder:

```bash
git clone https://github.com/vamsi-ram-p/claude-creator-skills
cp -r claude-creator-skills/skills/one-liner ~/.claude/skills/
```

On Windows (PowerShell): `Copy-Item -Recurse claude-creator-skills\skills\one-liner $env:USERPROFILE\.claude\skills\`

## Related skills

[`ceo-mode`](../ceo-mode/README.md), [`video-grab`](../video-grab/README.md)

## How to use

Type `/one-liner` followed by what you want, for example:

```
/one-liner landing page for my yoga studio
```

Claude asks for anything it still needs, shows a plan or prompts first, and tells you the cost before spending any credits.

## How it works

The skill walks Claude through these stages (full detail in `SKILL.md`):

- **Step 1: Interpret (silently, cheaply)**: Read the one-liner and work out the likely goal, the deliverable, the audience, and the key unknowns.
- **Step 2: Offer 3-4 elaborated prompts**: Each option should be a different interpretation or direction, not the same prompt in different words. Vary along the dimension that matters most (scope, output format, audience, d
- **Step 3: Execute the chosen prompt**: Restate the chosen prompt in one line, then do the work exactly as that prompt specifies.
- **Token rules**: No preamble, no explaining what you are about to do beyond one sentence.

## What it needs

- Nothing extra

## Files

- `SKILL.md`

## Notes

- Write or paste your own lyrics. The skills never type out song lyrics for you.
- Only use songs, footage and pictures you have the rights to post.
