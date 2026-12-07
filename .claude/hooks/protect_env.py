"""Claude Code hook: block reading/editing real env files (.env, .env.prod…).

.env.example stays allowed.

Why a hook and not a line in CLAUDE.md: an instruction can be missed, a hook always runs.
Claude Code sends the tool call as JSON on stdin; exit code 2 blocks it and shows stderr to Claude.
"""

import json
import sys
from pathlib import PurePath

call = json.load(sys.stdin)
path = call.get("tool_input", {}).get("file_path", "")
name = PurePath(path).name
if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
    msg = f"Blocked: {name} holds secrets. Edit .env.example and ask the user to update {name}."
    print(msg, file=sys.stderr)
    sys.exit(2)
