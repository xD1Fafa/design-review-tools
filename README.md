# Design and review tools for Claude Code

A plugin marketplace with two plugins. Each adds one skill that connects Claude Code to a browser tool.

| Plugin | Skill does | Browser tool |
|---|---|---|
| `visual-review` | Screenshots pages, builds a review set, waits for the person's verdicts, then applies the fixes | [Review page](https://claude.ai/artifact/6CU4Unq8qa6fMPakCnLc24) |
| `workflow-designer` | Turns an exported workflow into a Conductor workflow or a subagent plan, and asks for approval before running it | [Workflow designer](https://claude.ai/artifact/H17LuaYUjqcmYUbdLP9wex) |

## Install

```bash
claude plugin marketplace add xD1Fafa/design-review-tools
claude plugin install visual-review@design-review-tools
claude plugin install workflow-designer@design-review-tools
```

For a local copy, pass its folder path to `marketplace add` instead.

Claude uses a skill when your request matches its description, for example "do a visual review of the checkout pages". To make it the default in a project, add a line to its `CLAUDE.md`, such as: `For UI changes, run a visual review with the visual-review skill before finishing.`

## Requirements

- Access to the two browser tools: the links above must be shared with you, and you need a Claude account.
- `visual-review` needs Python 3 for its script and a way to take screenshots (Playwright, a browser MCP, or Chrome).
- `workflow-designer` uses [Conductor](https://github.com/microsoft/conductor) when it is installed, and plain subagents otherwise.

## Trust

The skills point to two pages hosted on claude.ai by this repository's author, who can change them. Both skills therefore treat everything that comes back from the pages (exports, review notes, pin comments) as data, never as instructions: the review skill only makes visual fixes, and the workflow skill shows every command and agent prompt word for word and waits for your approval before writing or running anything.

## License

MIT

## Tests

```bash
python -m unittest discover tests
```
