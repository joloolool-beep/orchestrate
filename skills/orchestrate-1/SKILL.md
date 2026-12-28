---
name: orchestrate-1
description: Quick start for /orchestrate in mode 1, Token saver (same quality, cheaper on medium and big jobs). Only when the user types /orchestrate-1.
argument-hint: "[what to do]"
---

Read `${CLAUDE_PLUGIN_ROOT}/skills/orchestrate/SKILL.md` and follow it. Where that file has a placeholder for the plugin's folder, put `${CLAUDE_PLUGIN_ROOT}`. The mode is already picked: **1, Token saver**, so don't show the menu. The session id its counter asks for is ${CLAUDE_SESSION_ID}

The task is what the user wrote after the command: $ARGUMENTS
(If that's empty, it's what the conversation is about right now. If that isn't clear either, ask what to work on.)
