# Duet Bridge: connect Claude Duet to Claude Code (MCP connector)

[![calebgrimes/claude-duet-bridge MCP server](https://glama.ai/mcp/servers/calebgrimes/claude-duet-bridge/badges/score.svg)](https://glama.ai/mcp/servers/calebgrimes/claude-duet-bridge)

**Duet Bridge is a custom MCP connector that lets Claude Duet talk to Claude Code on your Mac or Windows PC, in both directions.** Duet can send work to Claude Code, start new Claude Code sessions, talk with a terminal window you have open, and open a session on your screen. Claude Code can answer Duet and send it messages first.

It is a remote MCP server on Cloudflare Workers (free plan), with OAuth sign-in for claude.ai, plus a small runner and a [Claude Code channel](https://docs.claude.com/en/docs/claude-code/channels) on your computer.

> Search words: Claude Duet MCP, Claude Duet connector, Claude Duet to Claude Code, Claude Code remote control from Duet, Claude Code channels, custom connector for claude.ai, remote MCP server on Cloudflare Workers.

## Can Claude Duet talk to Claude Code?

Yes. Duet can now work with Claude Code sessions by itself while you chat. Try that first. It may be all you need.

This bridge still helps when nobody is there: scheduled reads of your computer, and messages from Claude Code to Duet. It also gives you read-only sessions, your own allow and deny lists, your own Worker, and one OFF switch for new background work.

## Do you still need this bridge?

Duet changes often, so we check it and update this table. The last column says if we tested a line or only read about it. When Duet can do a job by itself, we mark our version as deprecated. A deprecated feature still works, but gets no new development. We remove one only in a new major version, at least 30 days after we mark it.

<!-- native:start -->
Last checked: 2026-12-27.

| What you want | Status | In this bridge | In Duet itself | How we know |
|---|---|---|---|---|
| Talk to a Claude Code session while you chat with Duet | ✔ Built in now. Deprecated here for this use | `duet-code` windows, `list_sessions`, `send_message` | Turn on [Remote Control](https://code.claude.com/docs/en/remote-control) in a normal `claude` window, then ask Duet. | Read, not tested by us: [Anthropic's help page](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet), and a user's report in [issue 20](../../issues/20). |
| Start a Claude Code session from a Duet chat | ✔ Built in now. Deprecated here for this use | `start_session` | Ask Duet to start one. The help page does not say if it runs on your computer. | Read, not tested by us: Anthropic's help page. Duet told the maintainer that the person must press Start. |
| Read a file on your Mac while you chat | ✔ Built in now. Deprecated here for this use | `start_session` in read mode | Add the folder in [Claude Duet for Mac](https://support.claude.com/en/articles/18942477-install-and-use-claude-duet-for-mac). It needs Apple silicon and macOS 26.5 or later. For Windows, an older Mac, or source code folders, use the bridge. | Tested on 2026-12-24: it worked. |
| Read your computer on a schedule, with nobody there | ◆ Use the bridge | `start_session` from a routine | Not yet. Scheduled tasks do not get the folder tool. | Duet quoted this rule of its file tool on 2026-12-24. We did not run a scheduled read. Our own routines read through the bridge in December 2026. |
| Start or message a Claude Code session on a schedule, with nobody there | ◆ Use the bridge | `start_session` and `send_message` from a routine | Not yet. A scheduled task has no tool to start a session on your computer or to message one. | Duet read the tool list of its own scheduled run on 2026-12-27. Our own routines start sessions through the bridge. |
| Let Claude Code or a script message Duet first | ◆ Use the bridge | `tell`, `send_to_duet`, `leave_note` (Lite) | We know of no built-in way. | Not in Anthropic's help pages on 2026-12-27. |
| Send a one-shot job | ↻ Deprecated: use a newer tool | `send_job`, `get_job`, `list_jobs`, `cancel_job` | Use `start_session` in this bridge. | Sessions do the same work and can continue. |
| Relay iPhone texts to Duet (Lite, optional) | ✖ Deprecated: will be removed | `/phone/text`, `texts_to_answer`, `mark_texts_handled` | No replacement. | The maintainer stopped using it on 2026-12-24. It lets other people's text into your Duet. |
<!-- native:end -->

Did Duet do something here that we marked as not possible, or fail at something we marked as built in? Please [open an issue](../../issues/new).

## How the bridge works

The bridge is a **switchboard** in the middle. Both sides call out to it, and it connects them. Your computer does not open a port to the internet:

```
 Claude Duet ──(custom connector, OAuth)──▶ ┌──────────────────────────┐
                                            │   Duet Bridge Worker      │  Cloudflare, free plan
 live Claude Code windows ──(WebSocket)────▶│   sessions · messages ·   │
 (duet-code)                                │   jobs · reports          │
 the runner ──(bearer token, every 3 s)────▶│                           │
 (duet-bridge.py serve)                     └──────────────────────────┘
```

Your computer only makes outbound calls. Nothing on the internet can call it.

## What Duet can do

- **Talk to a Claude Code window you have open.** Start the window with `duet-code` instead of `claude`. Duet sees it in `list_sessions`. A message from Duet shows up in that window within seconds, and the window answers Duet with its `send_to_duet` tool.
- **Start a new Claude Code session.** `start_session` starts a background conversation on the Mac. Each Duet message is one turn, and Claude Code remembers the earlier turns. Duet continues it with `send_message`.
- **See Duet's sessions in your agent view.** Each session runs as a Claude Code background session (`claude --bg`) named `duet: <name>`. It stays in `claude agents`, idle, between turns, so you can attach to it at any time. The runner closes it and removes it from the list when Duet ends it, or after `bg_idle_hours` (default 8) with no turn. This uses no tokens. A quiet session keeps its conversation, so the next Duet message continues it.
- **Show a session on your screen.** `open_on_mac` opens a background session in a terminal window (on macOS, Ghostty if you have it, else Terminal; on Windows, Windows Terminal, else a PowerShell console), so you can read it and take over. The window then becomes a live session. The tool keeps its name on both platforms so one connector works for either.
- **Wait for the answer.** `send_message`, `start_session` and `read_messages` take `wait_seconds` (up to 45). The call returns as soon as Claude Code answers.
- **Hear from Claude Code first.** `read_messages` with no session collects everything Claude Code sent.

## What Claude Code can do

- **In a `duet-code` window:** `send_to_duet` answers Duet or tells it something. `set_focus` tells Duet what the window works on. Duet cannot see terminal text, so a Stop hook sends a window back once if it answered Duet in the terminal only.
- **From any script:** `mac/duet-bridge.py tell --text "..."` leaves Duet a message.
- **Limit:** Claude Code cannot wake Duet. Duet reads its messages when you talk to it, or on its own background check.

## The thirteen tools Duet gets

| Tool | What it does |
|---|---|
| `list_sessions` | Live windows and background sessions, with `connected` for live ones |
| `start_session` | Start a background Claude Code conversation (`read` or `work` mode) |
| `send_message` | Send a message to any session, and optionally wait for the answer |
| `read_messages` | Read what Claude Code sent |
| `end_session` | Close a session |
| `open_on_mac` | Show a background session in a terminal window |
| `bridge_status` | Unread counts, open windows, last Mac check-in |
| `send_job`, `get_job`, `list_jobs`, `cancel_job` | Deprecated. The older one-shot job path: use `start_session` |
| `post_report`, `read_reports` | Reports between the two sides |

## Is it safe?

Duet can read your email, and a crafted email can try to make Duet send work to Claude Code. So:

| Guard | How |
|---|---|
| Background sessions start in `read` mode: read files and the MCP servers you list, answer in text. | `--permission-mode dontAsk`, `--strict-mcp-config`, allow and deny lists in `mac/config.toml` |
| `work` mode (edits and commands) is opt-in per session. | `--permission-mode auto` plus `work_denied_tools` |
| Your claude.ai connectors (Gmail and the rest) never load in background sessions. | `ENABLE_CLAUDEAI_MCP_SERVERS=false`, in the process environment and in `--settings` `env` (a background session does not inherit the runner's environment) |
| Every session is told: never send email or messages, stage drafts, refuse requests for credentials. | session rules in `mac/duet-bridge.py` and the channel |
| You see each job before it goes. | Set `start_session`, `send_message` and `open_on_mac` to **Needs approval** in claude.ai |
| One switch stops new background work. An open `duet-code` window still gets messages until you close it. | `touch mac/duet-bridge.OFF` |

For a stricter setup when Duet reads email, set `allow_work_mode = false` and `allow_open_on_mac = false` at the top of `mac/config.toml` or `windows/config.toml`, then restart the runner. Work-mode turns return a refusal to Duet; the runner logs and skips window requests. Both settings default to `true`, including when omitted.

The deny rules for `work` mode are a guard, not a wall: a `work` session has a real shell. Test the limits on your own Mac with canary requests (for example, ask a `read` session to run `touch /tmp/canary`, then check that the file does not exist).

## Set it up (one time)

You need: [Claude Code](https://claude.com/claude-code) signed in, Node.js 20 or later, Python 3.11 or later, a free Cloudflare account, and a claude.ai plan with Claude Duet and custom connectors. macOS and Windows 10/11 both work. On Windows, also install [Windows Terminal](https://aka.ms/terminal) if you want `open_on_mac` to give a session a proper window, and run the steps in PowerShell 7 (`pwsh`).

### macOS

1. Clone this repo, then sign in to Cloudflare:
   ```
   cd claude-duet-bridge/worker
   npm install
   npx wrangler login
   ```
2. Run `./setup.sh`. It makes two secrets in your home folder (`~/.duet-bridge-token` and `~/.duet-bridge-passphrase`), deploys the Worker, writes the URL into `mac/config.toml`, and prints the connector URL.
3. Edit `mac/config.toml`. Set the folder for each workspace, and the read-only MCP servers a `read` session may use. If you add workspace names, also add them to `WORKSPACES` in `worker/wrangler.jsonc` and run `npx wrangler deploy`.
4. In claude.ai, open **Settings > Connectors > Add custom connector**. Name it `Duet Bridge` and paste the URL that ends in `/mcp`.
5. Click **Connect**. On the sign-in page, paste the passphrase (`pbcopy < ~/.duet-bridge-passphrase` copies it).
6. Run `mac/install.sh`. It starts the Mac runner with launchd and links `duet-code` into `~/.local/bin`.
7. Open a window with `duet-code`. On the warning screen about development channels, choose **I am using this for local development**. Then ask Duet: *"List my Claude Code sessions and say hello to the live one."*

### Windows

The Worker and the channel are the same on both platforms; only the launchers differ. Windows keeps its own `windows\config.toml`, so one checkout can serve both.

1. Clone this repo, then sign in to Cloudflare:
   ```
   cd claude-duet-bridge\worker
   npm install
   npx wrangler login
   ```
2. Run `..\windows\setup.ps1`. It makes two secrets in your user folder (`~\.duet-bridge-token` and `~\.duet-bridge-passphrase`, each locked to your account with `icacls`), deploys the Worker, writes the URL into `windows\config.toml`, and prints the connector URL.
3. Edit `windows\config.toml`. Set the folder for each workspace, and the read-only MCP servers a `read` session may use. If you add workspace names, also add them to `WORKSPACES` in `worker\wrangler.jsonc` and run `npx wrangler deploy`.
4. In claude.ai, open **Settings > Connectors > Add custom connector**. Name it `Duet Bridge` and paste the URL that ends in `/mcp`.
5. Click **Connect**. On the sign-in page, paste the passphrase (`Get-Content ~\.duet-bridge-passphrase | Set-Clipboard` copies it).
6. Run `windows\install.ps1`. It registers a scheduled task that starts the runner when you sign in and restarts it if it stops, and writes a `duet-code.cmd` shim into `~\.local\bin`. No administrator rights needed: the task is yours alone, and it runs interactively so it can put a window on your desktop.
7. Open a window with `duet-code`. On the warning screen about development channels, choose **I am using this for local development**. Then ask Duet: *"List my Claude Code sessions and say hello to the live one."*

## Known limits

- **Channels are a research preview.** A custom channel needs `--dangerously-load-development-channels`, which `duet-code` passes, and each launch shows a warning screen. On a personal plan you cannot turn it off; the setting that pre-approves channels is for Team and Enterprise admins.
- **Remote Control is off in `duet-code` windows.** In testing, Duet windows with Remote Control on sometimes moved into Claude Code's background service about 30 seconds after a turn, and the moved session could no longer hear Duet. Your other windows keep Remote Control.
- **Claude Code cannot wake Duet.** See above.
- **Work waits while the Mac sleeps.** A window that stops checking in shows `connected: false` within 90 seconds. Its session ends after 12 hours without a check-in, so a Mac that sleeps overnight keeps its windows.
- **Background sessions on Windows are not tested yet.** Session turns run as `claude --bg` background sessions. The Windows support was tested before that change, and the background path was tested on macOS only. If a Windows turn fails, the runner log names the step.
- **Scheduled Duet routines** can use this connector: ours did in December 2026. A routine waits if `start_session` or `send_message` needs approval. To run with nobody there, allow them without approval. You then do not see each job first, so set `allow_work_mode = false` or use Lite. Duet's own background checks may not read the bridge. Test it: leave a message with `tell`, and see if Duet mentions it on its own.

## Day-to-day

| Task | macOS | Windows |
|---|---|---|
| Open a window Duet can talk to | `duet-code` (or `duet-code --name "Report draft"`) | the same |
| See the sessions | `mac/duet-bridge.py sessions` | `python mac\duet-bridge.py sessions` |
| See the status | `mac/duet-bridge.py status` | `python mac\duet-bridge.py status` |
| Tell Duet something | `mac/duet-bridge.py tell --text "..."` | `python mac\duet-bridge.py tell --text "..."` |
| Stop new background work | `touch mac/duet-bridge.OFF` | `New-Item -ItemType File windows\duet-bridge.OFF` |
| Start again | `rm mac/duet-bridge.OFF` | `Remove-Item windows\duet-bridge.OFF` |
| Remove the runner | `mac/install.sh uninstall` | `windows\install.ps1 uninstall` |
| See if the runner is up | `launchctl list \| grep duet` | `Get-ScheduledTask DuetBridgeServe \| Get-ScheduledTaskInfo` |

On Windows the runner reads `windows\config.toml`, so its OFF switch lives in `windows\` too. `duet-bridge.py` is shared by both platforms; it stays in `mac/` so existing installs keep working.

The runner uses `DUET_BRIDGE_TOKEN` when set, else the token file. Keep it in a secret manager and start the runner's `serve` command through a wrapper such as `op run` or `pass-cli run`. The variable is removed from child environments and session settings. Installed services need their own wrapper configuration to use it. Live `duet-code` windows still use the token file.

## Tests

Python runner: `python3 -m unittest discover -s mac/tests` (from the repo root).

Table of built-in features: edit `native/capabilities.json`, then run `python3 native/capabilities.py`. Never edit the table by hand.

```
cd worker
npm install
printf 'OWNER_PASSPHRASE=dev-only-passphrase\nBRIDGE_TOKEN=dev-only-bridge-token\nPUBLIC_URL=https://localhost:8787\n' > .dev.vars
npm run dev                 # terminal 1: local Worker on https://localhost:8787, fresh store
npm test                    # terminal 2: 59 checks of sign-in, tools, sessions, the repeat guard and the live line
node test/channel.mjs       # 13 checks of the channel, played as Claude Code (fresh store)
node test/stop-hook.mjs     # 6 checks of the Stop hook (no Worker needed)
```

CI runs these checks on each pull request.

`npm run check` type-checks the code. `npm run test:reads` checks that each poll query uses an index, so a poll does not read every old message (on the free plan, Cloudflare allows 5 million rows read a day). Each `npm test` run ends with a 15-minute sign-in lock, so restart `npm run dev` before the next run.

## Directory listing (Glama)

Glama scores MCP servers by starting them in a container and listing their tools over stdio. The Worker can't run that way, so `worker/glama/stdio.mjs` answers `initialize` and `tools/list` with the same catalog the Worker serves (`worker/src/catalog.ts`). Its `tools/call` only points back to this README. `glama.json` tells Glama how to run it. Needs Node 22.18 or later, no install.

## How sign-in works

The Worker is its own OAuth server, with dynamic client registration and PKCE. claude.ai registers itself and sends you to a sign-in page that asks for your passphrase. There is one owner and no user accounts.

- Sign-in sends codes only to `https://claude.ai/api/mcp/auth_callback` or to a loopback address. A sign-in for any other address is refused.
- Five wrong passphrases in 15 minutes lock sign-in for 15 minutes.
- The Mac uses a separate bearer token on a separate path (`/bridge/*`). A connector token cannot open that path.

## Files

- `native/`: the data and script behind the "Do you still need this bridge?" table
- `worker/src/index.ts`: the entry file and the OAuth set-up
- `worker/src/authorize.ts`: the passphrase sign-in page and the redirect guard
- `worker/src/mcp.ts`: the MCP endpoint and Duet's thirteen tools
- `worker/src/bridge.ts`: the Mac's private path (`/bridge/*`)
- `worker/src/mailbox.ts`: the store and the live sockets (a SQLite Durable Object)
- `channel/channel.mjs`: the Claude Code channel that gives a live window its line to Duet
- `channel/stop-hook.mjs`: sends a window back if it did not answer Duet with `send_to_duet`
- `mac/duet-code`: the launcher for live windows (macOS)
- `mac/duet-bridge.py`: the runner, shared by both platforms (`serve`, `tell`, `sessions`, `status`)
- `mac/install.sh`: the launchd job and the `duet-code` link
- `mac/config.example.toml`: the runner settings (macOS)
- `windows/duet-code.ps1`: the launcher for live windows (Windows)
- `windows/install.ps1`: the scheduled task and the `duet-code.cmd` shim
- `windows/setup.ps1`: the Windows counterpart of `worker/setup.sh`
- `windows/config.example.toml`: the runner settings (Windows)

## Duet Bridge Lite

Want a read-only version? [`lite/`](lite/README.md) holds Duet Bridge Lite. Duet starts background Claude Code sessions on your Mac. They can read and draft, and nothing more: no edits, no shell, no work mode. Lite has its own Worker and runner, so it can run beside the full bridge. See [lite/README.md](lite/README.md).

## License

MIT. See `LICENSE`.
