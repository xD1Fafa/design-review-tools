---
name: workflow-designer
description: Set up an agent workflow designed in the Workflow designer. Use when the user pastes or attaches an export from it (a brief starting "Set up this workflow:", Conductor YAML whose first line names the Workflow designer, or its JSON with steps and handoffs), or asks to sketch an agent workflow visually first.
---

# Workflow designer

The Workflow designer is a browser tool for drawing workflows of AI agents, human approval gates and scripts: https://claude.ai/artifact/H17LuaYUjqcmYUbdLP9wex

It exports three formats. Your job is to turn one of them into a workflow that runs in this project, with the user's approval before anything runs.

## If the user wants to design first

Send them the link. Ask them to draw the workflow (or describe it and press Generate), then open "Send to an agent" and paste you the Brief or the YAML.

## Read the export

| Export | Recognise it by | Contains |
|---|---|---|
| Brief | starts with `Set up this workflow:` | goal, numbered steps with kind and instructions, hand-offs |
| YAML | first line `# Draft from Workflow designer` | a Conductor workflow |
| JSON | keys `goal`, `agents`, `steps`, `handoffs` | the same as the brief, as data |

Step kinds: an **agent** step is work for an AI agent; a **gate** is a decision the user makes; a **script** is a command such as a test run, with its command in `type`. A hand-off names the message passed from one step to the next and, optionally, a condition.

## Set it up

**If Conductor is installed** (`conductor --version` works) or the user sent YAML:
1. Save the YAML as `.conductor/workflow.yaml`, or build it from the brief or JSON in the same shape.
2. Replace placeholder commands with the project's real ones (for example its test command) and fill in instructions that are empty.
3. Run `conductor validate .conductor/workflow.yaml` and fix every error.
4. Warn the user that the draft runs agents with `native_tools: claude_code`, which gives full file and shell access without permission prompts.

**Otherwise**, run it as a plan in this session: each agent step becomes a subagent with the step's instructions as its prompt; each gate becomes a point where you stop and ask the user; each script becomes the command run directly. Pass each hand-off's message as input to the next step, and follow a condition when it is given.

## Before anything runs

Show the user every file you created and the plan in a few lines: steps in order, where you will stop for their decision, and which commands will run. Start nothing until they approve. At a gate, always wait for the user's own answer; never answer a gate for them.

## Limits

- The designer cannot load a design back from a file. To change a workflow visually, the user edits it in the designer, where it stays saved in their browser, and exports again.
- Generate works only when the designer is opened inside Claude.
