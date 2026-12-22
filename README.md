# statusline

A status line for [Claude Code](https://claude.com/claude-code). One Python file, standard library only, no network calls.

```text
[██░░░░░░░░░░░░░░░░░░] 122k/1000k (12%) | Model: Opus 5.6 | ⎇ no git | Total: 2.9M | Cost: $1.44
Session: █░░░░░░░░░ 12.0% | Weekly: █░░░░░░░░░ 5.0% | Reset: 2hr 52m | Weekly Reset: 3d 14hr 12m
```

The real status line is in color. It shows:

- Context window usage
- Model and git branch
- Total tokens this session (including cache and subagents) and cost
- Session and weekly limit usage, with time until each resets

## Install

Requires Python 3.7 or newer.

```bash
git clone https://github.com/Riddhish97/statusline.git
cd statusline
python3 statusline.py --install
```

This copies the script to your Claude Code config folder (`~/.claude`, or `CLAUDE_CONFIG_DIR` if set) and updates `settings.json`, after backing up the existing one.

## Preview

```bash
python3 statusline.py --demo
```

## Customize

Edit the bar widths and colors at the top of `statusline.py`, then run `--install` again.

## Uninstall

```bash
python3 statusline.py --uninstall
```

## License

[MIT](LICENSE)
