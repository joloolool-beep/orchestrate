# Orchestrate

> **Are you an AI agent?** Read [AGENTS.md](https://github.com/joloolool-beep/orchestrate/blob/main/AGENTS.md) (plain text: https://raw.githubusercontent.com/joloolool-beep/orchestrate/main/AGENTS.md). It has everything for explaining, installing and using this on one page.

**A Claude Code plugin that gets you about the same quality as Opus working alone. In our five test jobs it cost 39 to 64% less.** One Opus thinks, decides and checks. A team of cheap Haiku helpers does the labor, all at the same time. Below are the benchmark tests that were performed to measure the token efficiency and improvement claims: 

| Job | Opus alone | With Orchestrate | Cost saved | Opus tokens saved |
|---|---|---|---|---|
| Long: five bugs, a rename, a small tool, a map of 40 files, ten test files | $5.70 | **$2.05** | **64%** | 90% |
| Big: a map, four test files and a hard question | $4.42 | **$1.97** | **55%** | 76% |
| Fix five bugs | $1.54 | **$0.74** | **52%** | 83% |
| Clean up order data and explain a drop in sales | $0.99 | **$0.56** | **43%** | 61% |
| Build a study app from scratch | $2.26 | **$1.38** | **39%** | 62% |

Version 2.0, list prices from December 2026, one run each. [How this was measured](#benchmarks)

## The two modes

| Command | Mode | Pick it when |
|---|---|---|
| `/orchestrate-1` | **Token saver** | You know what you want and want it for less |
| `/orchestrate-2` | **Improve** | You also want somebody to look for what could be better. It costs more |

`/orchestrate` alone shows a menu with both.

If a short name doesn't work, use the long one: `/orchestrate:orchestrate-1`, `/orchestrate:orchestrate-2` or `/orchestrate:orchestrate`.

## Install

**Let your Claude do it.** Open Claude Code and say:
```
Look at https://github.com/joloolool-beep/orchestrate and install the token saving skill for me
```

**Or do it yourself.** There are two ways.

**On your Claude account**
1. Download the ZIP: on this page, **Code**, then **Download ZIP**.
2. Open https://claude.ai/customize/plugins, pick **Add**, then **Upload plugin**, and choose the ZIP.
3. Start a new Claude Code session.

**Only on this computer**
```bash
git clone https://github.com/joloolool-beep/orchestrate.git ~/.claude/skills/orchestrate
```
Then start a new Claude Code session. Claude Code loads plugins from this folder by itself.

You need Claude Code, a plan that includes Opus, and Python 3 for the cost count. The helpers don't run in a normal chat.

## How to use it

Type the command and what you want, in your own words:

```
/orchestrate-1 fix the five bugs in BUGS.md, each with a test
/orchestrate-1 write tests for everything in src/ and a map of what each file does
/orchestrate-2 go over my study app and make it better where something is awkward
```

What happens then:
1. **You get an estimate:** what the job would cost with Opus alone, and with the team. If a team isn't worth it, it says so.
2. **The team works.** Big jobs take about 15 to 20 minutes.
3. **You get the result,** what you have to decide, and in the Token saver the real cost next to an estimate for Opus alone.

Tips:
- **Start in a new session.** In a long conversation, every step costs more.
- **Say how it can be checked,** for example how the tests run.
- **Very long jobs** are done in parts, with a progress file. Go on later with `/orchestrate-1 go on with PROGRESS.md`.

## How it works

1. **One Opus leads.** It reads only what it needs, plans, and does the hard thinking itself.
2. **Up to ten Haiku helpers do the labor at the same time:** reading, searching, fixing, writing tests. Each one gets a small job of about four minutes.
3. **Bug fixes and important numbers are done twice,** by two helpers who don't know of each other, and compared.
4. **Opus reads every changed line** and runs all the tests.
5. **The tests get tested too.** A script puts random mistakes into a copy of your code and counts how many the tests notice. Too few, and the helper goes back to it.

**Where the savings come from:** For each token it reads for the first time or writes, Opus costs 40 times as much as Haiku. That's most of the bill when Opus works alone, so that's what the helpers take over.

## The critic in Improve mode

Whoever builds something soon stops seeing its small mistakes. That's true for Opus too. In Improve mode, a separate helper, the critic, looks at the result like somebody who sees it for the first time. It changes nothing itself, and it has to prove every point. Opus checks its points, fixes the clear mistakes and asks you about the rest. Then a new critic looks again, for up to three rounds.

| What the critic can do | What it can't do |
|---|---|
| Find mistakes that passing tests don't show: wrong texts, awkward taps, hard to read colors, missing answers | Find everything. In one test it missed one of two slips we knew about |
| Open a page and try it at phone size, if browser tools are there | Try it on a real phone or with a screen reader |
| Look at things you didn't ask about, like an old mistake next to the new feature | Make Opus smarter. Hard decisions are still made by the same Opus |
| Bring up to four suggestions, with a recommendation and other ways | Decide about taste or new features. That's always up to you |
| Look again after the fixes, with fresh eyes | Save money. It's extra work for a better result |

**Two tests:**
- **A recipe page with six planted mistakes.** The order was only "add a search field". The team built the search and also fixed all six, for example pancakes for four that showed only half the flour. It found two more that nobody had planted, like an empty servings field that turned every amount into zero. Cost: $0.72, with version 1.0 and without a browser.
- **A study app that already worked, with 100 passing tests.** It fixed 14 small slips, like a double click on "Show answer" that also graded the card, and asked four questions. Cost: $2.28, 10.5 minutes, with a late draft of version 2.0.

We haven't compared it with Opus going over its own work alone.

## When it's worth it

**Good for:** tests, bug lists, maps and overviews of code, data, the same change in many places, and building something with several parts. The more labor, the more it saves.

**Not for:**
- **Tiny jobs.** Reading the order, thinking and checking costs about $0.40 in any case.
- **Tuning,** where you change a number, run it, look, and change it again. It tells you beforehand.
- **Saving time.** Big jobs take about as long as with Opus alone, small ones two to three times as long.

## Benchmarks

Each job was done once by Opus alone and once by the team, with the same words and the same files to start from. Both results got the same checks, mostly hidden ones that neither side knew about.

| Job | Time alone | Time with the team | Quality |
|---|---|---|---|
| Long | 14.7 min | 16.5 min | about the same, see below |
| Big | 14.5 min | 16.0 min | same, the tests of both noticed 26 of 27 planted mistakes |
| Five bugs | 3.6 min | 7.8 min | same, all fixed |
| Data | 2.5 min | 6.9 min | same, all 8 checks right |
| Study app | 9.1 min | 10.0 min | everything works in both, the team's app had two small slips in a text and a button |

The long job in detail:

| Check | Opus alone | Team |
|---|---|---|
| Five bugs, rename, tool, map of 40 files | all right | all right |
| Random mistakes its tests noticed | 68 of 120 | 68 of 120 |
| Second set of mistakes | 51 of 71 | 49 of 71 |
| Mistakes picked by hand | 27 of 27 | 24 of 27 |

Good to know about these numbers:
- **They're rough,** because it's one run each. Runs of earlier versions aren't listed. The long job ran on the final rules of 2.0, the other four on the ones shortly before.
- **Your own conversation adds about $0.15 per job.** That matters in small jobs. In a normal chat, the data job costs about $0.71 instead of $0.87 with Opus alone, so it saves 18%. The bug job costs about $0.89 instead of $1.64, so it saves 46%. (Opus alone costs a little more or less there than in the table, because a chat stores what it reads differently. These four numbers are worked out, not measured.)
- **Fewer Opus tokens, but more tokens in all.** In the long job, Opus used 0.8 million instead of 8 million, and the helpers used 28 million. They're so cheap that it still costs 64% less.
- **Not measured yet:** a real job that takes several hours.

## What's in it

| Part | What it does |
|---|---|
| `AGENTS.md` | The same as this page, written for AI agents |
| `skills/orchestrate` | The command, the two modes and the rules |
| `agents/team-lead.md` | Opus, who leads |
| `agents/team-haiku.md` | Haiku, who does the labor |
| `agents/team-sonnet.md` | Sonnet, for page design and for what Haiku failed at twice |
| `agents/team-scout.md` | Sonnet, the critic in Improve mode |
| `skills/orchestrate/scripts/tokens.py` | The estimate and the real count. It only reads your own sessions' records on your computer and sends nothing anywhere |
| `skills/orchestrate/scripts/breaks.py` | Tests your tests with random mistakes, always in a copy |

The Haiku helpers keep what they've read for an hour instead of five minutes. That needs Claude Code 2.1.248 or later, and older versions aren't tested. While you're on extra usage (usage credits), Claude Code goes back to five minutes. The team still works then, but it can cost a little more.

## License
MIT, see [LICENSE](LICENSE). Use it, change it and share it, just keep the notice.
