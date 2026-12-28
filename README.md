# Orchestrate

Opus leads a team of cheaper helpers (Haiku and Sonnet) on a coding job, and checks what they did.

## Put it on your account
1. Open https://claude.ai/customize/plugins and sign in.
2. Pick **Add**, then **Upload plugin**, and choose the zip (`orchestrate.zip`, or on GitHub: **Code**, then **Download ZIP**).
3. Start a new session. It's made for Claude Code, and the helpers don't run in a normal chat.

Only want it in the terminal? Unzip it and put the `orchestrate` folder into `~/.claude/skills/`.

## Use it
Type `/orchestrate` and what you want done, and pick a mode from the menu. Or go straight to one:

| Command | Mode | Good for |
|---|---|---|
| `/orchestrate-1` | Token saver | Big jobs with mostly simple work |
| `/orchestrate-2` | Improve | A helper keeps looking for what could be better, and you decide |
| `/orchestrate-3` | Parallel builder | Getting done sooner |

If a short name doesn't work, use the long one, like `/orchestrate:orchestrate` or `/orchestrate:orchestrate-1`.

Start it in a new session, because a long conversation makes every step cost more.

## Good to know
- You need Python 3 for the cost estimate, and a plan that includes Opus.
- In practice jobs with version 1.0, Token saver was 52% and 62% cheaper on mostly simple work, and about twice as slow. On one job with a hard question it cost 42% more. That was fixed afterwards, but the whole job wasn't run again. Each was measured once, so these are rough.
- New in 1.1: long test runs wait with Haiku, and the dearer helpers never wait more than about four minutes at a time. After five minutes, everything they've read has to be paid for again. How much that saves hasn't been measured yet.
- The cost script only reads your own session's usage numbers on your computer. It sends nothing anywhere.

## License
MIT, see [LICENSE](LICENSE). Use it, change it and share it, just keep the notice.
