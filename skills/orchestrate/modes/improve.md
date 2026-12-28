# Improve: somebody keeps asking what could be better

You lead as always. New is the **scout** (`subagent_type: "orchestrate:team-scout"`), who builds nothing and only looks for ways to make the result better: how it looks, how it feels to use, the logic, the code.

## A round
1. **Start the builders and a scout in the same message.** The scout looks at what's already there while the others build. Give it the folder, the user's words, how to run or open the thing, and which files are being changed right now. If the thing has a page or screens and a browser is allowed, have the scout look at it there: what's cut off or hard to read can't be seen in code.
2. **When all are back, sort what the scout found:**
   - **Clear:** do it now, without asking. All four have to be true: it's a mistake or an obvious gap (broken, unreadable, contradicts itself, crashes, no answer after a tap, a typo), it's small and easy to undo, it's inside this job, and hardly anybody would want it the other way.
   - **A choice:** everything else. Anything about taste, a new feature, another way it works, a bigger rebuild, or something outside the job. Never do these without the user.
   - **No proof or not true:** drop it. Check what the scout claims before you act on it.
3. **Hand out the clear ones** (or do them yourself, if they're a few lines) and check them like everything else. Nothing that worked may break.
4. **A new scout** looks at the new state. A fresh one, because the old one no longer sees what it has got used to. Tell it what's already fixed, already suggested, or already turned down.

Stop when a scout finds nothing clear anymore, or after three rounds. Then report.

## The report
As always, plus two lists:
- **Improved without asking:** one line each, what and why.
- **For the user to decide:** at most four, the most useful first. For each one: a question, why it matters in one sentence, your recommendation with the reason, and one or two other ways, with what each costs or changes.

When the user has picked, you get their choices by message. That's a new round: build them, with a new scout next to it. Don't bring back what they turned down.
