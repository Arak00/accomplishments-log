# accomplishments-log

Automate [Jenny Wanger's accomplishments-log framework](https://jennywanger.com/articles/i-thought-i-was-a-product-builder-my-own-records-said-something-else/) — two LLM-driven routines that build your career receipts in the background, so you stop forgetting what you've actually done.

- **Praise Log (weekly)** — scans Slack channels, DMs, GitHub PR comments, Gmail, and Gemini meeting transcripts for verbatim praise directed at you. Appends to a Google Doc with permalinks. DMs you a summary every Friday.
- **Actions Log (monthly)** — synthesizes ~10 substantive accomplishments from the same sources, mapped to your quarterly goals, with a "Setbacks & context" note for the quieter weeks. Fires on the 1st of each month.

Built for [claude.ai/code Routines](https://claude.ai/code/routines) but the prompts work anywhere you can call Slack, GitHub, Gmail, and Drive tools (Anthropic API directly, n8n, Zapier, custom script).

## Why this exists

Your sense of how you're doing is unreliable. The way out isn't a feelings adjustment — it's records. Wanger:

> When I looked at my accomplishments log, my own records said something else.

Two logs that fight different distortions:

- **Praise** catches in-the-moment validation that decays from memory the moment your boss closes the Slack thread. Verbatim quotes, captured ad-hoc, never paraphrased.
- **Actions** forces a monthly "what did I actually do" reflection with a *Connection to goals* column that turns chore-tracking into career narrative.

This library automates the capture across the tools you already use, so the log stays current without willpower.

## What you get

| File | What it is |
|---|---|
| `prompts/praise-log-weekly.md` | The weekly Praise Log prompt, parameterized with `{{placeholders}}`. |
| `prompts/actions-log-monthly.md` | The monthly Actions Log prompt, parameterized. |
| `config.example.yaml` | The configuration surface — your Slack ID, GitHub handles, repos, quarterly themes. |
| `render.py` / `render.sh` | Renderer that substitutes `{{placeholders}}` from your config. Indent-aware. Python 3 + PyYAML. |
| `setup.md` | Step-by-step to create both routines on claude.ai/code, plus pointers for n8n / Zapier / raw API. |
| `examples/` | Sanitized samples of what your Praise Log and Actions Log look like once the routines have been running for a few weeks. |

## Quick start (claude.ai/code Routines path)

1. **Connect** Slack, Google Drive, and Gmail at <https://claude.ai/customize/connectors>. Make sure your Slack scope includes DMs (`im:history`, `mpim:history`) — the highest-signal praise often lives there.
2. **Copy** `config.example.yaml` → `config.yaml` and fill in your details. Don't commit `config.yaml`.
3. **Render** the prompts:
   ```bash
   pip install pyyaml
   ./render.sh prompts/praise-log-weekly.md  -o rendered/praise.md
   ./render.sh prompts/actions-log-monthly.md -o rendered/actions.md
   ```
4. **Create** the two routines at <https://claude.ai/code/routines> following [`setup.md`](setup.md) — paste in the rendered prompts.
5. **Triage** when the first Slack DM arrives. The Google Doc is the canonical record.

See [`examples/`](examples/) for sanitized samples of what the output looks like.

## What it scans

| Source | Praise Log | Actions Log |
|---|:-:|:-:|
| Slack channels | ✓ | ✓ |
| Slack DMs + group DMs | ✓ | ✓ |
| GitHub PRs + review comments | ✓ | ✓ |
| Gmail | ✓ | ✓ |
| Gemini meeting transcripts (Google Drive) | ✓ | ✓ |

The Slack DM scan is the most fragile piece — Slack's search API behavior depends on the connector's OAuth scopes, and the prompt reports `Slack DM scan: X hits / Y conversations` in every run summary so you can audit it.

## What it doesn't do (yet)

- **Real screenshots.** Routine sandboxes don't have a browser or your auth cookies. Output is rich markdown blockquotes with permalinks — visually distinct, but you'll click through to the original Slack/GitHub for the actual screenshot. A `local-screenshot-pass.md` recipe using Playwright is on the roadmap.
- **Notion output.** Google Docs only at v0.1. Notion isn't currently exposed as a claude.ai Routines connector; PRs to add a Notion adapter welcome once it is.
- **Auto-triage.** Pattern-matching has deliberately high recall and low precision. Every entry needs a human pass. That's the point: over-capture beats miss.

## Design principles

- **Verbatim quotes, always.** Paraphrasing defeats the framework. The prompts reject "leveraged" / "spearheaded" / résumé padding.
- **DM, never channel.** Praise summaries are personal. The routine refuses to post to a Slack channel even on lookup failure.
- **Append-only.** Each run reads the existing log, appends, writes back. Prior content is never overwritten.
- **Report source health.** Every run DMs per-source counts (`channels: A, DMs: B, GitHub: C, Gmail: D, Meetings: E`) so a silent source is visible immediately.
- **Five sources, not one.** The point isn't any one channel — it's redundancy. Praise that lives only in a Tuesday standup transcript still gets caught.

## Credits

- Framework: [Jenny Wanger](https://jennywanger.com/) — the accomplishments-log idea is hers, including the praise/actions split and the screenshot emphasis.
- Implementation pattern: claude.ai/code Routines + multi-source scan.

## License

MIT. See [LICENSE](LICENSE).
