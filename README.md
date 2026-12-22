# statusline

A status line for [Claude Code](https://claude.com/claude-code). One Python file, standard library only, no network calls.

It shows:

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
