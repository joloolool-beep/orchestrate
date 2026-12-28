---
name: orchestrate-3
description: Quick start for /orchestrate in mode 3, Parallel builder (several helpers build at once, for speed). Only when the user types /orchestrate-3.
argument-hint: "[what to do]"
---

Read `${CLAUDE_PLUGIN_ROOT}/skills/orchestrate/SKILL.md` and follow it. Where that file has a placeholder for the plugin's folder, put `${CLAUDE_PLUGIN_ROOT}`. The mode is already picked: **3, Parallel builder**, so don't show the menu. The session id its counter asks for is ${CLAUDE_SESSION_ID}

The task is what the user wrote after the command: $ARGUMENTS
(If that's empty, it's what the conversation is about right now. If that isn't clear either, ask what to work on.)
