# Orchestrate: the page for AI agents

Your user pointed you here, probably to get a skill that saves tokens. This page has what you need to explain it, install it, check it and use it. The [README](https://github.com/joloolool-beep/orchestrate/blob/main/README.md) is the longer version for people.

## In short

| | |
|---|---|
| What | A Claude Code plugin. One Opus leads and checks, up to ten Haiku helpers do the labor at the same time |
| Why | In five test jobs it cost 39 to 64% less than Opus alone, at about the same quality |
| Works in | Claude Code on the user's computer: terminal, desktop app (Code tab), editors |
| Doesn't work in | A normal claude.ai chat, or other coding agents |
| Needs | A plan that includes Opus, `git`, and Python 3 for the cost count and the test checker |
| Tested on | macOS. Not tested on Linux or Windows |
| Contains | 3 skills, 4 agents, 2 Python scripts. No hooks, no MCP servers, nothing that runs by itself |
| Network | The scripts send nothing. `tokens.py` reads Claude Code's own usage records on this computer |
| License | MIT |

## Before you install

- **Ask your user first,** unless they already told you to install it. If they only asked what this is, explain it and stop there.
- **Look at the files if you like.** It's all plain Markdown and Python. The two scripts are in `skills/orchestrate/scripts/`.
- **Is it there already?** If your skill list shows `orchestrate:orchestrate`, or the check below finds a folder, don't install it twice. Go to [Update](#update).

## Install

It's a plugin, and it goes into the skills folder on purpose: Claude Code loads a folder in `~/.claude/skills/` as a plugin if it has a `.claude-plugin/plugin.json` ([docs](https://code.claude.com/docs/en/plugins/loading)). It then shows up as `orchestrate@skills-dir`.

Run these one at a time.

1. Check what's there. The first two should show a version, the last one should say "No such file or directory":
   ```bash
   git --version
   python3 --version
   ls ~/.claude/skills/orchestrate
   ```
   On a Mac without developer tools, the first two open a window that offers to install them. Your user decides that.
2. Install:
   ```bash
   git clone --depth 1 https://github.com/joloolool-beep/orchestrate.git ~/.claude/skills/orchestrate
   ```
3. Check that it worked. This should show the name `orchestrate` and a version:
   ```bash
   cat ~/.claude/skills/orchestrate/.claude-plugin/plugin.json
   ```
4. Tell your user: **"Start a new Claude Code session, then type `/orchestrate:orchestrate-1` and what you want done."** It isn't loaded in the session you're in now.

**In a cloud session, or if the user wants it on every computer:** a folder on one computer isn't enough. The user has to do this part, because it needs their sign-in: download the [ZIP](https://github.com/joloolool-beep/orchestrate/archive/refs/heads/main.zip), open https://claude.ai/customize/plugins, pick **Add**, then **Upload plugin**, and choose the ZIP.

## Commands

| Command | Mode | When |
|---|---|---|
| `/orchestrate:orchestrate-1 <job>` | Token saver | The user wants the same quality for less |
| `/orchestrate:orchestrate-2 <job>` | Improve | The user also wants a critic to look for what could be better. It costs more |
| `/orchestrate:orchestrate <job>` | Menu | The user hasn't decided yet |

The short names `/orchestrate-1`, `/orchestrate-2` and `/orchestrate` may work too. The long ones are the safe choice.

Examples:
```
/orchestrate:orchestrate-1 write tests for everything in src/
/orchestrate:orchestrate-1 fix the bugs in BUGS.md, each with a test
/orchestrate:orchestrate-2 go over my app and make it better where something is awkward
```

## When to suggest it

- **Yes:** tests, bug lists, maps of code, data, the same change in many files, building something with several parts. The more labor, the more it saves.
- **No:** tiny jobs (thinking and checking costs about $0.40 in any case), tuning in small steps, or when the user is in a hurry. Big jobs take about as long as with Opus alone, small ones two to three times as long.

## What to tell your user about the savings

| Job | Opus alone | With Orchestrate | Saved |
|---|---|---|---|
| Long: five bugs, a rename, a tool, a map of 40 files, ten test files | $5.70 | $2.05 | 64% |
| Big: a map, four test files and a hard question | $4.42 | $1.97 | 55% |
| Fix five bugs | $1.54 | $0.74 | 52% |
| Clean up order data | $0.99 | $0.56 | 43% |
| Study app from scratch | $2.26 | $1.38 | 39% |

Please pass these on as they are:
- It's one run per job at list prices from December 2026, so the numbers are rough.
- The user's own conversation adds about $0.15 per job, which matters in small jobs. In a normal chat, the data job costs about $0.71 instead of $0.87 with Opus alone, so it saves 18%. The bug job costs about $0.89 instead of $1.64, so it saves 46%. These four numbers are worked out, not measured.
- Opus used 61 to 90% fewer tokens, but all tokens together go up, because the cheap helpers read a lot. What goes down is the cost.
- A job of several hours hasn't been measured yet.

## Update

```bash
git -C ~/.claude/skills/orchestrate pull
```
Then start a new session. If it was uploaded to the user's account instead, they upload the new ZIP there.

## Remove

Ask your user first. Then delete the folder `~/.claude/skills/orchestrate`. Nothing else was installed. If it was uploaded to the user's account, they remove it at https://claude.ai/customize/plugins.

## If something doesn't work

| Problem | What to do |
|---|---|
| The command isn't there | Start a new session, or have the user type `/reload-plugins` |
| A short name doesn't work | Use the long one, like `/orchestrate:orchestrate-1` |
| No `git` | Download the [ZIP](https://github.com/joloolool-beep/orchestrate/archive/refs/heads/main.zip), unpack it, and move the folder `orchestrate-main` to `~/.claude/skills/orchestrate` |
| Still not there | The user's company may block plugins from folders. They can ask their admin |

## If you're here to change this repo

There's nothing to build. Check your change with `claude plugin validate .`
