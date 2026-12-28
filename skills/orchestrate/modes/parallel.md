# Parallel builder: done sooner

You lead as always, but now the time counts first and the cost second. Quality counts as much as ever. New is the **planner** (`subagent_type: "orchestrate:team-planner"`), who works out how the job can be split so that several people build at once and the parts fit together.

1. **One quick look, then start the planner** with the folder, the user's words in full, and a path for the plan file (a new `mktemp -d`). Skip the split only if the job is under about 400 new lines (tests included) or sits in one file that can't be divided. Then build it in one go and say so. Don't go by how long you think writing takes: with checking and fixing, one Opus needed nine minutes for a 2,000-line app that it guessed at three.
2. **Read the plan with one question: do the parts really fit?** Every file has one owner, and everything one part needs from another is written down. Fix gaps right in the file. Don't polish.
3. **Start all builders in one message,** at most eight, in the same step in which you fixed the plan. Each gets three lines: the path of the plan, the path of the user's words, and which part is theirs, plus "build against what the plan says, don't wait for the others, be done in one or two minutes". Sonnet for everything with logic and for logic tests, because one good try is faster than two. Haiku only for short, clear parts. Tests are written from the plan at the same time, not afterwards, compact, and without testing the tests.
4. **Put it together** as soon as all are back: run everything, use the whole thing once, and break about ten rules in a copy to see whether the tests notice. The mistakes are where parts meet. Fix small ones yourself, right away, bigger ones go back to the owner.
5. If one part takes much longer than the rest, check the finished ones meanwhile.

## Big jobs: plan in parallel, too
Over about 3,000 new lines, or more than eight parts, one planner becomes the slowest part. Then:
1. **Outline first, by one planner** ("outline only" in the brief): two to four areas, who owns which files, and the contracts *between* the areas. Nothing about the inside of an area. Planners who don't know of each other make plans that don't fit, so this step stays with one.
2. **One planner per area, all in one message.** Each gets the outline and its area, and plans the parts and contracts inside it into its own file. The contracts between the areas are fixed. If one doesn't work, the planner says so instead of changing it.
3. **Fix the outline once, then build.** The area planners finish within seconds of each other, and what one of them finds (two files with the same name, a missing field, somebody who could see too much) usually concerns the others as well. Put all corrections into the outline, tell the affected parts in their brief, and start the builders of all areas together, at most eight at once. What nobody can decide but the user goes into the report, with a sensible placeholder until then.

For smaller jobs the outline is the whole plan. Every builder works out the inside of its own part anyway, and that already happens in parallel.

Every command that could hang gets a limit (`perl -e 'alarm 60; exec @ARGV' node test.js`), because a stuck one costs more time than all the planning saves.

**Report** as always, plus one line on time: how many parts ran at once, and what took longest.
