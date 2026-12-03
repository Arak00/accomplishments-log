---
name: accomplishments-log
description: Set up two scheduled agent routines that keep an accomplishments log for you (Jenny Wanger's framework). A weekly Praise Log collects verbatim praise aimed at you from Slack channels and DMs, GitHub PR comments, Gmail and Gemini meeting transcripts. A monthly Actions Log turns the same sources into 8-15 accomplishments mapped to your quarterly goals. Use when someone says "set up my accomplishments log", "praise log", "actions log", "track my wins" or "brag doc".
---

# accomplishments-log

This skill builds the two routine prompts from the user's details and walks them through scheduling them. Everything is in this folder:

- `prompts/praise-log-weekly.md` and `prompts/actions-log-monthly.md` are prompt templates with `{{placeholders}}`
- `config.example.yaml` lists every setting
- `render.py` fills in the placeholders (Python 3 + PyYAML)
- `setup.md` covers the three ways to run it (claude.ai Routines, the Anthropic API, n8n/Zapier)
- `examples/` shows what the two logs look like after a few weeks

## 1. Collect the config

If a `config.yaml` already exists in the user's working folder, show it and ask whether anything changed. Otherwise copy `config.example.yaml` to `config.yaml` in the working folder and fill it in by asking, in one pass:

1. Full name and first name as they appear in Slack and meeting transcripts
2. Work email and Slack member ID (Slack profile → ⋮ → Copy member ID)
3. GitHub usernames, most likely first, and the repos they author or review in
4. 3-6 quarterly goals, worded the way they'd say them to their manager
5. Timezone, to work out the cron times (cron runs in UTC)

Keep the default praise patterns and bot list unless the user wants changes. Remind them not to commit `config.yaml`, because it holds their IDs.

## 2. Render the prompts

```bash
pip install pyyaml   # only if missing
python3 <this skill folder>/render.py <this skill folder>/prompts/praise-log-weekly.md  -c config.yaml -o rendered/praise.md
python3 <this skill folder>/render.py <this skill folder>/prompts/actions-log-monthly.md -c config.yaml -o rendered/actions.md
```

If the renderer warns about unresolved placeholders, fix the config and render again. Show the user the top of each rendered prompt.

## 3. Schedule the routines

Ask where they want them to run, then follow the matching section of `setup.md`:

- **claude.ai/code Routines** (default): connect Slack, Google Drive and Gmail at claude.ai/customize/connectors. The Slack connection must include DM access (`im:history`, `mpim:history`) or the DM scan returns nothing. Create one routine per rendered prompt: weekly on Friday afternoon for praise, monthly on the 1st for actions. If a routine-scheduling tool is available in this session, offer to create them directly.
- **Anthropic API or n8n/Zapier**: point them to the matching section of `setup.md`.

## 4. Smoke test

Ask the user to run each routine once. The first run creates `Accomplishments Log/Praise Log` and `Actions Log` as Google Docs and sends them a Slack DM with counts per source. If the DM says `Slack DM scan: 0 hits / 0 conversations`, the Slack connection is missing DM access: reconnect it.

## Rules the prompts enforce

- Quotes are copied word for word, never paraphrased
- Summaries go to the user by DM only, never to a channel
- The logs only grow: each run appends and never overwrites earlier sections
- Every run reports a count for each source, so a silent source shows up straight away
