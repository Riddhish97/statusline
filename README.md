# Usage Status Line for Claude Code

```
[██░░░░░░░░░░░░░░░░░░] 122k/1000k (12%) | Model: Opus 5.6 | ⎇ main | Total: 2.9M | Cost: $1.44
Session: █░░░░░░░░░ 12.0% | Weekly: █░░░░░░░░░ 5.0% | Reset: 2hr 52m | Weekly Reset: 3d 14hr 12m
```

## Install

Needs Python 3.9 or later. In your terminal:

```
claude plugin marketplace add Riddhish97/statusline
claude plugin install usage-status-line@usage-status-line-marketplace
```

Then start Claude Code and run `/usage-status-line:setup`.

After updating the plugin, run `/usage-status-line:setup` again.

## Remove

Run `/usage-status-line:remove` in Claude Code first, then in your terminal:

```
claude plugin uninstall usage-status-line@usage-status-line-marketplace
```

## What it does on your computer

- **Runs:** one Python script, after Claude's replies and every 30 seconds.
- **Reads:** the session data Claude Code sends it, the current session's transcript files (to add up token counts) and the project's `.git/HEAD` file (for the branch name).
- **Writes:** only when you run setup or remove. It copies the script to `usage-status-line.py` in your Claude config folder and edits `statusLine` in `settings.json`, after making a backup.
- **Never:** uses the network, starts other programs or collects data.

## Notes

- Session and Weekly show `--` until Claude's first reply, and only fill in on Pro, Max and Ultra plans.
- Cost is Claude Code's estimate, not your bill.
- Total counts every token in the session, including cached ones.

This is an independent project, not made or endorsed by Anthropic.
