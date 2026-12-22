#!/usr/bin/env python3
"""Usage status line for Claude Code.

Python standard library only. No network access, and it starts no other programs.
Reads: the session data Claude Code sends it, this session's transcript (token
counts only) and the project's .git/HEAD file (branch name).
Writes: only during --install and --uninstall, inside your Claude config folder.

  Install:    python3 statusline.py --install   (add --replace to replace another one)
  Preview:    python3 statusline.py --demo
  Uninstall:  python3 statusline.py --uninstall
"""
import glob
import json
import os
import re
import shutil
import sys
import time

# ---- Things you may want to change ----------------------------------------
CONTEXT_BAR = 20    # width of the context bar, in characters
LIMIT_BAR = 10      # width of the session and weekly bars
FULL, EMPTY = "█", "░"
BLUE, TEAL, PURPLE = "38;5;111", "38;5;30", "38;5;96"
WHITE, RED, GREY = "38;5;255", "38;5;203", "38;5;242"
# ---------------------------------------------------------------------------

CONFIG = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
SETTINGS = os.path.join(CONFIG, "settings.json")
TARGET = os.path.join(CONFIG, "usage-status-line.py")


def paint(color, text):
    return f"\033[{color}m{text}\033[0m"


def bar(pct, width):
    filled = round(max(0, min(100, pct)) / 100 * width)
    if pct > 0:
        filled = max(1, filled)
    return FULL * filled + EMPTY * (width - filled)


def short(n):
    if n >= 999_950:
        return f"{n / 1e6:.1f}M"
    return f"{n / 1e3:.1f}k" if n >= 1000 else str(int(n))


def countdown(resets_at):
    if not resets_at:
        return "--"
    minutes = max(0, int(resets_at - time.time())) // 60
    days, minutes = divmod(minutes, 1440)
    hours, minutes = divmod(minutes, 60)
    if days:
        return f"{days}d {hours}hr {minutes}m"
    return f"{hours}hr {minutes}m" if hours else f"{minutes}m"


def clean(text, limit=60):
    """Drop control characters, so a file or name cannot send terminal codes."""
    text = "".join(c for c in str(text) if c.isprintable())
    return text if len(text) <= limit else text[:limit - 1] + "…"


def git_branch(folder):
    """Read the branch from .git/HEAD. Git itself is never started."""
    try:
        folder = os.path.abspath(folder)
        while not os.path.exists(os.path.join(folder, ".git")):
            parent = os.path.dirname(folder)
            if parent == folder:
                return "no git"
            folder = parent
        git_dir = os.path.join(folder, ".git")
        if os.path.isfile(git_dir):  # worktrees and submodules point elsewhere
            with open(git_dir, encoding="utf-8", errors="replace") as f:
                target = f.read(4096).strip()
            if not target.startswith("gitdir:"):
                return "no git"
            git_dir = os.path.join(folder, target[7:].strip())
        head_file = os.path.join(git_dir, "HEAD")
        if not os.path.isfile(head_file):
            return "no git"
        with open(head_file, encoding="utf-8", errors="replace") as f:
            head = f.read(4096).strip()
    except (OSError, ValueError):
        return "no git"
    if head.startswith("ref:"):
        return clean(head[4:].strip().removeprefix("refs/heads/")) or "no git"
    return clean(head[:7]) or "no git"


def total_tokens(transcript):
    """All tokens this session: input, output and cache, subagents included."""
    if not transcript:
        return 0
    files = [transcript]
    folder = os.path.splitext(transcript)[0]
    files += glob.glob(os.path.join(glob.escape(folder), "subagents", "**", "*.jsonl"),
                       recursive=True)
    seen = {}  # one reply can span several lines, so keep one count per reply
    for path in files:
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                for line in f:
                    if '"usage"' not in line:
                        continue
                    try:
                        entry = json.loads(line)
                        message = entry["message"]
                        usage = message["usage"]
                        key = message.get("id") or entry.get("uuid")
                        seen[key] = sum(usage.get(k) or 0 for k in (
                            "input_tokens", "output_tokens",
                            "cache_creation_input_tokens", "cache_read_input_tokens"))
                    except (ValueError, KeyError, TypeError, AttributeError):
                        continue
        except OSError:
            continue
    return sum(seen.values())


def layout(parts, width):
    """Join parts with ' | ', starting a new line when the terminal is narrow."""
    lines, used = [[]], 0
    for part in parts:
        size = len(re.sub(r"\033\[[0-9;]*m", "", part))
        if lines[-1] and used + 3 + size > width:
            lines.append([])
            used = 0
        used += size + (3 if lines[-1] else 0)
        lines[-1].append(part)
    return "\n".join(paint(GREY, " | ").join(line) for line in lines)


def render(data, total=None, branch=None):
    context = data.get("context_window") or {}
    used = context.get("total_input_tokens") or 0
    size = context.get("context_window_size") or 200_000
    pct = used * 100 / size
    folder = (data.get("workspace") or {}).get("current_dir") or data.get("cwd") or "."
    if total is None:
        total = total_tokens(data.get("transcript_path"))
    model = clean((data.get("model") or {}).get("display_name") or "?")
    cost = (data.get("cost") or {}).get("total_cost_usd") or 0

    limits = data.get("rate_limits") or {}
    session = limits.get("five_hour") or {}
    weekly = limits.get("seven_day") or {}

    def limit(label, color, window):
        value = window.get("used_percentage")
        text = "--" if value is None else f"{value:.1f}%"
        return paint(color, f"{label}: {bar(value or 0, LIMIT_BAR)} {text}")

    width = int(os.environ.get("COLUMNS") or 120) - 4
    first = [
        paint(BLUE, f"[{bar(pct, CONTEXT_BAR)}] {used / 1000:.0f}k/{size / 1000:.0f}k ({pct:.0f}%)"),
        paint(TEAL, f"Model: {model}"),
        paint(PURPLE, f"⎇ {branch or git_branch(folder)}"),
        paint(WHITE, f"Total: {short(total)}"),
        paint(RED, f"Cost: ${cost:.2f}"),
    ]
    second = [
        limit("Session", PURPLE, session),
        limit("Weekly", TEAL, weekly),
        paint(GREY, f"Reset: {countdown(session.get('resets_at'))}"),
        paint(GREY, f"Weekly Reset: {countdown(weekly.get('resets_at'))}"),
    ]
    return layout(first, width) + "\n" + layout(second, width)


def demo():
    now = time.time() + 5
    return render({
        "model": {"display_name": "Opus 5.6"},
        "cost": {"total_cost_usd": 1.44},
        "context_window": {"total_input_tokens": 122_000, "context_window_size": 1_000_000},
        "rate_limits": {
            "five_hour": {"used_percentage": 12, "resets_at": now + 2 * 3600 + 52 * 60},
            "seven_day": {"used_percentage": 5, "resets_at": now + 3 * 86400 + 14 * 3600 + 12 * 60},
        },
    }, total=2_900_000, branch="no git")


def load_settings():
    if not os.path.exists(SETTINGS):
        return {}
    try:
        with open(SETTINGS, encoding="utf-8-sig") as f:
            settings = json.load(f)
    except ValueError as error:
        sys.exit(f"{SETTINGS} is not valid JSON ({error}). Nothing was changed.")
    if not isinstance(settings, dict):
        sys.exit(f"{SETTINGS} is not a JSON object. Nothing was changed.")
    return settings


def save_settings(settings):
    if os.path.exists(SETTINGS):
        backup = f"{SETTINGS}.backup-{time.strftime('%Y%m%d-%H%M%S')}"
        shutil.copy2(SETTINGS, backup)
        print(f"Backed up your settings to {backup}")
    with open(SETTINGS, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)
        f.write("\n")


def is_ours(settings):
    command = str((settings.get("statusLine") or {}).get("command", ""))
    return TARGET.replace("\\", "/") in command


def install(replace=False):
    os.makedirs(CONFIG, exist_ok=True)
    settings = load_settings()
    if settings.get("statusLine") and not is_ours(settings) and not replace:
        sys.exit("You already have a different status line:\n"
                 f"  {json.dumps(settings['statusLine'])}\n"
                 "Nothing was changed. Run again with --install --replace to replace it.")
    source = os.path.abspath(__file__)
    if os.path.realpath(source) != os.path.realpath(TARGET):
        if os.path.exists(TARGET):
            shutil.copy2(TARGET, f"{TARGET}.backup-{time.strftime('%Y%m%d-%H%M%S')}")
        shutil.copyfile(source, TARGET)

    def quote(path):
        path = path.replace("\\", "/")
        return f'"{path}"' if " " in path else path

    settings["statusLine"] = {
        "type": "command",
        "command": f"{quote(sys.executable)} -I {quote(TARGET)}",
        "refreshInterval": 30,  # keeps the reset countdowns moving while idle
    }
    save_settings(settings)
    print("Installed. Open Claude Code and send a message to see it:\n")
    print(demo())


def uninstall():
    settings = load_settings()
    if not is_ours(settings):
        sys.exit("This status line is not installed. Nothing was changed.")
    del settings["statusLine"]
    save_settings(settings)
    print(f"Removed from settings. You can now delete {TARGET}")


def main():
    for stream in (sys.stdin, sys.stdout):
        stream.reconfigure(encoding="utf-8")
    option = sys.argv[1] if len(sys.argv) > 1 else ""
    if option == "--install":
        install(replace="--replace" in sys.argv)
    elif option == "--uninstall":
        uninstall()
    elif option == "--demo":
        print(demo())
    elif option:
        sys.exit(__doc__)
    else:
        print(render(json.load(sys.stdin)))


if __name__ == "__main__":
    main()
