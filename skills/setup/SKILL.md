---
description: Turn on the usage status line, or update it after a plugin update.
disable-model-invocation: true
---

Run this command (if `python3` is missing, try `python`, then `py -3`):

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/statusline.py" --install
```

If it says a different status line already exists, show the user that status line and ask whether to replace it. Only if they agree, run the same command with `--replace` added.

If no Python 3.9 or later is available, say so and stop. Do not install Python.

Finish by telling the user whether it worked, where their settings backup is if one was made, and that the status line appears after their next message.
