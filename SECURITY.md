# Security

## Supported versions

Only the latest release gets fixes. Update before you report a problem.

## Report a problem

Please do not put the details in a public issue. [Open an issue](../../issues/new) that says only that you found a security problem and which part it is in (`worker/`, `lite/`, `channel/`, `mac/` or `windows/`). The maintainer then opens a private line to you. Never send your real token, passphrase or Worker URL.

## What to protect

- **The passphrase** signs a connector in. A person who has it, and your Worker URL, can send work to Claude Code on your computer.
- **The bridge token** lets a runner read and answer your sessions. The full bridge and Lite each have their own Worker, token and passphrase.
- **`PHONE_TOKEN`** (Lite, optional, deprecated) opens `/phone/text`. That door takes text that other people wrote. If you do not use it, do not set the token. The door then stays shut.
- **`leave_note`** (Lite) lets any signed-in connector put a note in Duet's inbox.

## Limits by design

- Lite sessions are read-only: `dontAsk`, a strict MCP list, and a deny list. A read-only session is only as safe as the MCP servers that you add.
- `work` mode in the full bridge has a real shell. Its deny rules are a guard, not a wall. Turn it off with `allow_work_mode = false`.
- The OFF file stops new background work. It does not close an open `duet-code` window.
