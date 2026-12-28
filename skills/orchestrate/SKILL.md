---
name: orchestrate
description: Opus leads a team of Haiku and Sonnet helpers on a coding job, in one of three modes: 1 Token saver (same quality, cheaper on medium and big jobs, with an estimate and a real count), 2 Improve (keeps looking for ways to make the result better, the user decides), 3 Parallel builder (splits the job and builds the parts at the same time). Use when the user types /orchestrate, asks for one of these modes or the model team, or when a brief for this session says to use it. Works in any project.
argument-hint: "[1 | 2 | 3] [what to do]"
---

# Orchestrate

Opus decides, briefs and checks. Haiku and Sonnet helpers do the work. What costs money is Opus's own reading, writing and steps, because every step reads the whole conversation again. So size the job up first, then keep your own steps few. Long waits cost, too: after five minutes without a step, a helper pays for everything it has read again. So long test runs wait with Haiku, never with an Opus helper.

**Quality comes first, in every mode.** The result is as good as if Opus had done it alone, only the labor is cheaper. Never skip a check to save, and never hand over something you'd have done better without saying so.

## Which mode
| | Mode | For |
|---|---|---|
| 1 | **Token saver** | The same quality for less, on medium and big jobs |
| 2 | **Improve** | The job, plus somebody who keeps asking what could be better |
| 3 | **Parallel builder** | Done sooner, with several builders at once |

**Named already?** `/orchestrate-1`, `-2` or `-3`, or a number or name after `/orchestrate`: start with it, don't ask.

**Not named?** Show the menu first, before anything else: AskUserQuestion, header "Mode", question "Which mode should the team work in?", with these three options in this order:
- "1 Token saver": Same quality, cheaper. Opus decides and checks, Haiku and Sonnet do the labor. You get an estimate first and the real count after. Usually slower.
- "2 Improve": A scout keeps looking for ways to make it better while the team works. Clear mistakes get fixed, everything else you decide.
- "3 Parallel builder": A planner splits the job, and several helpers build at once. For speed.

If the task clearly fits one of them best, add "(Recommended)" to that one, but keep the order, because the numbers are the shortcuts. Nobody there to answer (a brief from another session)? Take 1.

The mode stays on for the whole conversation, until the user picks another one. No task yet? Say in one line which mode is on, and ask what to work on.

## 1. Size it up
One call: file list and sizes of what the job touches, how the tests run, and the estimate:

```
python3 "${CLAUDE_PLUGIN_ROOT}/skills/orchestrate/scripts/tokens.py" plan --session ${CLAUDE_SESSION_ID} --read <files or folders the job has to read> --lines <new or changed lines, roughly> --fixes <bugs> --questions <questions one look can answer> --hunts <questions that need experiments>
```

(No need to read the script. `--read` gets only the files the job really needs. A whole folder makes Opus alone look dearer than it is, and then the savings are wrong. `--hunts` counts topics, so "worse candy or silly prices, can they cheat?" is one. `--lines` counts what gets written in the end, and tests are usually shorter than you'd think.)

Tell the user in two or three lines what came out: about what the job would take with Opus alone and with the team, how much that saves, and whether it's big enough. It's an estimate, so call it one. In Token saver also say that it takes longer: two to three times as long as Opus alone in the practice jobs.

- **"too small"**: in Token saver, say so and do the job yourself without a team. The other two modes are about quality or speed, so go on if the user picked one.
- **"worth it"**: go on. No need to ask first.

**In plan mode** (nothing may be changed until the user approves): don't start the lead yet. In any mode, let `orchestrate:team-planner` plan with "plan mode" in the brief, first one for the outline ("outline only"), then one per area, all in one message. Put their plans together into one the user can read in two minutes: what gets built, in which parts, who does what, the estimate, and what they have to decide. Present it with ExitPlanMode. After the yes, start the lead with the approved plan in the brief. A job with one area needs only one planner.

## 2. Start the lead
One Agent call, `subagent_type: "orchestrate:team-lead"`. That's an Opus with an empty conversation. It leads the helpers there, because every step in this conversation would read everything said here again. It knows nothing of what was said, so the brief has:
- the folder, how the tests run, and what's off limits (the user's rules, files somebody else is working on, nothing published, no installs)
- **the user's own words**, complete, plus the decisions from this conversation that matter for the job
- mode 2: `Mode file: ${CLAUDE_PLUGIN_ROOT}/skills/orchestrate/modes/improve.md`, mode 3: `Mode file: ${CLAUDE_PLUGIN_ROOT}/skills/orchestrate/modes/parallel.md`

Don't solve the task in the brief. Then wait. Don't look in, and don't do parts of it here. Later wishes about the same job go to the same lead (SendMessage), because it still knows everything.

Can't start `orchestrate:team-lead`? Read `${CLAUDE_PLUGIN_ROOT}/agents/team-lead.md` (and the mode file) and lead by it right here.

## 3. Check and answer
A report is a claim. Run the tests or look at the result once yourself, and in the same call:

```
python3 "${CLAUDE_PLUGIN_ROOT}/skills/orchestrate/scripts/tokens.py" count <agent id of the lead> --session ${CLAUDE_SESSION_ID} --read ... --lines ... --fixes ... --questions ... --hunts ...
```
(the same numbers as before, corrected if the job turned out bigger or smaller)

Then answer: the result first, in plain words, with what the user has to decide or know. In Token saver add the short table from the count: tokens and cost of the team, the estimate for Opus alone, and what was saved. Say that the first is counted and the second estimated. If nothing was saved, say that too.

**In improve** there are suggestions at the end. Put them to the user with AskUserQuestion: one question each, at most four, the recommendation first and marked "(Recommended)", and always a choice to leave it as it is. What they pick is the next round. Stop when the user has had enough or nothing is left.
