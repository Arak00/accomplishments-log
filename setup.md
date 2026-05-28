# Setup

Three paths, from easiest to most flexible.

## Path A — claude.ai/code Routines (recommended)

The fastest path if you have a claude.ai account. End-to-end ~10 minutes.

### 1. Connect MCP connectors

Go to <https://claude.ai/customize/connectors> and connect:

- **Slack** — required.
  - Critical: when authorizing, make sure the scope includes DMs. Slack's OAuth screen will list `im:history` and `mpim:history` among the requested scopes. If those aren't present, the DM portion of the scan will return zero — and DMs are where the highest-signal praise usually lives.
- **Google Drive** — required (for Gemini meeting transcripts and the output Google Doc).
- **Gmail** — required.

GitHub doesn't need an MCP connector — claude.ai/code uses GitHub Integration auth and exposes `gh` CLI inside the routine sandbox automatically.

### 2. Fill in your config

```bash
cp config.example.yaml config.yaml
# edit config.yaml with your real values
```

The fields you need to change:

- `user.display_name`, `user.display_name_first`, `user.email`, `user.slack_id`
- `user.github_handles` — list your GitHub username variants, most-likely first
- `github.repos` — repos you author or review in
- `goals` — your quarterly themes (rewrite freely; this is the column the Actions Log maps to)
- `delivery.recipient_id` — usually identical to `user.slack_id`

### 3. Render the prompts

Use the included renderer (requires Python 3 + PyYAML):

```bash
pip install pyyaml

./render.sh prompts/praise-log-weekly.md  -o rendered/praise.md
./render.sh prompts/actions-log-monthly.md -o rendered/actions.md
```

The renderer reads `config.yaml`, substitutes every `{{placeholder}}`, and warns you about any it couldn't resolve. It's also indent-aware — multi-line values (like your repo list) keep their column alignment.

Don't have or want Python? The placeholders are plain Mustache-style `{{path.to.value}}` — find-and-replace in any editor works for a one-time setup.

### 4. Create the routines

Go to <https://claude.ai/code/routines> → **Create routine** for each:

| | Praise Log (weekly) | Actions Log (monthly) |
|---|---|---|
| **Name** | Accomplishments — Praise Log (weekly) | Accomplishments — Actions Log (monthly) |
| **Schedule** | `cron: 0 15 * * 5` *(use UTC; this is Fri 17:00 Paris CEST)* | `cron: 0 7 1 * *` *(1st of month at 09:00 Paris CEST)* |
| **Prompt** | paste your rendered `praise-log-weekly.md` | paste your rendered `actions-log-monthly.md` |
| **MCP connectors** | Slack, Google Drive, Gmail | Slack, Google Drive, Gmail |
| **Allowed tools** | Bash, Read, Write, Edit, Glob, Grep | Bash, Read, Write, Edit, Glob, Grep |
| **Model** | claude-sonnet-4-6 (or current default) | claude-sonnet-4-6 (or current default) |

### 5. Smoke-test

For each routine, hit **Run now** in the claude.ai UI. The first run will:

- Create `Accomplishments Log/Praise Log` (or `Actions Log`) as a Google Doc in your Drive
- DM you the summary

If the DM arrives with `Slack DM scan: 0 hits / 0 conversations`, your Slack connector lacks DM scope — go back to step 1 and re-authorize.

### 6. Optional — backfill historical praise

If you want praise from before the routines started running, you can create a one-off backfill routine. Pattern:

- Same prompt as `praise-log-weekly.md` but with a wider window (e.g. last 6 months)
- Use the `run_once_at` field instead of `cron_expression` (claude.ai/code accepts RFC3339 UTC timestamps)
- Add explicit chunking instructions: "Process in quarterly chunks, newest-first, append to the Doc immediately after each quarter (write-as-you-go for timeout resilience)."

A polished backfill template is on the roadmap.

---

## Path B — Anthropic API directly

If you want to run this outside claude.ai (e.g. in your own infra, on a self-hosted cron):

1. Get an [Anthropic API key](https://console.anthropic.com/).
2. Wire up [MCP servers](https://github.com/modelcontextprotocol) for Slack, Google Drive, and Gmail.
3. Use the rendered prompt as the user message in a `messages.create` call against a tool-using model (Sonnet 4.6 or Opus 4.7).
4. Cron the script.

This is more work but you control the runtime. Useful if your employer doesn't allow third-party agent platforms.

---

## Path C — n8n / Zapier / Make

The prompts are agent-agnostic. If your no-code platform supports Anthropic API + Slack + Drive + Gmail nodes, you can wire it up there. Two caveats:

- These platforms typically don't expose `gh` CLI — you'll need to swap the GitHub section for direct REST API calls.
- Meeting-notes scanning depends on Drive's Gemini-generated docs being searchable by name; verify that node coverage.

---

## Roadmap

Things that would make this more usable. PRs welcome.

- [x] `render.sh` / `render.py` helper that turns `config.yaml` + a prompt template into a rendered prompt
- [x] Sample outputs in `examples/`
- [ ] `create-routines.sh` that calls the claude.ai/code Routines API to create both routines from a single config (currently a manual paste step)
- [ ] Backfill prompt templates (channel-focused + DM-focused + meeting-notes-focused) as a separate `backfill/` directory
- [ ] Notion output adapter (when Notion connector lands in claude.ai Routines)
- [ ] Local Playwright screenshot pass — converts permalinks in the Google Doc into actual PNG screenshots in a Drive subfolder
- [ ] Smoke-test CI — render both prompts against `config.example.yaml` on every PR to catch unrendered placeholders
