---
name: orchestrate
description: Opus leads a team of cheap helpers on a coding job, in one of two modes: 1 Token saver (same quality for less, because Haiku helpers do the labor in parallel; with an estimate and a real count), 2 Improve (the same team, plus a scout who keeps looking for ways to make the result better; the user decides). Use when the user types /orchestrate, asks for one of these modes or the model team, or when a brief for this session says to use it. Works in any project.
argument-hint: "[1 | 2] [what to do]"
---

# Orchestrate

One Opus decides, does the hard thinking and checks. Haiku helpers do the labor, all at the same time. What costs money is what Opus reads for the first time, what it writes, and every break over five minutes. So working in parallel isn't a mode of its own anymore: it's how the savings come about.

**Quality comes first, in both modes.** The result is as good as if Opus had done it alone. Never skip a check to save, and never hand over something you'd have done better without saying so.

## Which mode
| | Mode | For |
|---|---|---|
| 1 | **Token saver** | The same quality for less. Big jobs take about as long as with Opus alone, small ones longer |
| 2 | **Improve** | The same, plus somebody who keeps asking what could be better |

**Named already** (`/orchestrate-1`, `-2`, or a number or name after `/orchestrate`)? Start with it, don't ask. Somebody asks for 3, "parallel" or "fast"? That's mode 1 now. Say so in half a sentence.

**Not named?** AskUserQuestion first, before anything else: header "Mode", question "Which mode should the team work in?", options in this order:
- "1 Token saver": Same quality for less. Opus decides and checks, cheap helpers do the labor all at once. You get an estimate first and the real count after.
- "2 Improve": The same team, plus a scout who keeps looking for ways to make it better. Clear mistakes get fixed, everything else you decide.

Nobody there to answer? Take 1. The mode stays on for the whole conversation. No task yet? Say which mode is on, and ask what to work on.

## 1. Size it up
One call, with the file sizes if you don't know them:

```
python3 "${CLAUDE_PLUGIN_ROOT}/skills/orchestrate/scripts/tokens.py" plan --session ${CLAUDE_SESSION_ID} --read <only the files the job really needs> --lines <new or changed lines> --fixes <bugs> --questions <questions one look can answer> --hunts <questions that need experiments> --tune <goals only reached by changing, running and looking again> --pages <pages to look at>
```

Tell the user in two lines what came out, and call it an estimate. No need to ask before you go on.
- **"too small"** or **"saves little"** (mostly tuning): in mode 1 say so and do it yourself, without a team. In mode 2 go on.
- **"long conversation"**: say in one line that a new session would be cheaper, and by how much.

**In plan mode:** make the plan yourself, in two minutes of reading: what gets built, in which parts, the estimate, what the user has to decide. Present it with ExitPlanMode, and put the approved plan into the brief.

## 2. Start the lead
One Agent call, `subagent_type: "orchestrate:team-lead"`: an Opus with an empty conversation. It knows nothing of what was said, so the brief has, in this order and no longer than it needs to be:
- the folder, how the tests run, what's off limits (the user's rules, files somebody else is working on, nothing published, no installs)
- **the user's own words,** complete, and the decisions from this conversation that matter
- in mode 2: `Mode file: ${CLAUDE_PLUGIN_ROOT}/skills/orchestrate/modes/improve.md`

Don't solve the task in the brief. Then wait. Don't look in, and don't do parts of it here. Later wishes about the same part go to the same lead (SendMessage) within a few minutes, else to a new one.

Can't start `orchestrate:team-lead`, or this session doesn't run on Opus and can't start one? Read `${CLAUDE_PLUGIN_ROOT}/agents/team-lead.md` and lead by it right here.

## Long jobs: in parts
More than one lead gets done in about 20 minutes? Cut the job into parts, each with a result that can be checked.
- **Parts that don't touch the same files start at the same time,** each with its own lead, at most two. Write into both briefs: "Another lead is working at the same time, so never more than five helpers at once." More than ten in all slows the computer down so much that it costs money (seen). The other parts wait their turn.
- **A progress file in the project** (`PROGRESS.md`, or the one that's there): the goal in the user's words, what's decided, done and next, how to test. Bring it up to date after every part.
- **A new lead for every part.** Its brief is the path of that file and the part.
- **A new session when this one gets long.** After a part, if the count says "long conversation" or the user comes back after more than an hour, say in one line that a new session saves the most, with the sentence to start it: `/orchestrate-1 go on with PROGRESS.md`. If you have a tool that can propose a session, propose the next part with it. Never start it yourself. Don't suggest `/compact` or `autoCompactWindow` to save: worked out on five real sessions, that cost the same or more.

## 3. Check and answer
A report is a claim. Run the tests or look at the result once yourself, and in the same call:

```
python3 "${CLAUDE_PLUGIN_ROOT}/skills/orchestrate/scripts/tokens.py" count <agent ids of all leads> --session ${CLAUDE_SESSION_ID}
```

Then answer: the result first, in plain words, with what the user has to decide or know. In mode 1 add the short table: cost of the team (counted), Opus alone (estimated, with its range), and what was saved. If nothing was saved, say that. If the count shows money lost to breaks, say so in one line.

**In mode 2** there are suggestions at the end. Put them to the user with AskUserQuestion: one question each, at most four, the recommendation first and marked "(Recommended)", and always a choice to leave it as it is. What they pick is the next round. Stop when the user has had enough or nothing is left.
