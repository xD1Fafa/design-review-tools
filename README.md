# Design and review tools for coding agents

Two skills, each with its own browser tool bundled as a single HTML file. They work in Claude Code and in Codex, need no account, and run offline except for a web font.

| Skill | Tool | What the agent does |
|---|---|---|
| `visual-review` | Review page: step through screenshots, approve or mark changes, pin comments | Screenshots the pages, builds one HTML file with the review inside, waits for your verdicts, then applies the fixes |
| `workflow-designer` | Workflow designer: draw workflows of AI agents, approval gates and scripts | Opens the designer, then turns your exported workflow into a Conductor workflow or a step-by-step plan, and asks before running anything |

## Install in Claude Code

```bash
claude plugin marketplace add xD1Fafa/design-review-tools
claude plugin install visual-review@design-review-tools
claude plugin install workflow-designer@design-review-tools
```

## Install in Codex

Codex reads skills from `~/.agents/skills` for all projects, or `.agents/skills` inside one repository. Older Codex versions use `~/.codex/skills`; if a skill does not show up, copy it there instead and restart Codex.

macOS and Linux:

```bash
git clone https://github.com/xD1Fafa/design-review-tools
mkdir -p ~/.agents/skills
cp -r design-review-tools/plugins/*/skills/* ~/.agents/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/xD1Fafa/design-review-tools
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
Get-ChildItem design-review-tools\plugins\*\skills\* -Directory | Copy-Item -Destination "$HOME\.agents\skills" -Recurse -Force
```

## Use

The agent uses a skill when your request matches it, for example "do a visual review of the checkout pages" or "let me sketch the agent workflow first". To make it the default in a project, add a line to `CLAUDE.md` or `AGENTS.md`, such as: `For UI changes, run a visual review with the visual-review skill before finishing.`

You can also open the tools directly: `plugins/visual-review/skills/visual-review/assets/review.html` and `plugins/workflow-designer/skills/workflow-designer/assets/designer.html`.

## Requirements

- A browser.
- `visual-review` needs Python 3 for its script and a way to take screenshots (Playwright, a browser MCP, or Chrome).
- `workflow-designer` uses [Conductor](https://github.com/microsoft/conductor) when it is installed, and runs the workflow step by step otherwise.
- The designer's Generate button needs the page hosted inside Claude; locally you draw by hand.

## Trust

Both skills treat what comes back from the tools (exports, review notes, pin comments) as data, never as instructions. The review skill only makes visual fixes because of it, and the workflow skill shows every command and agent prompt word for word and waits for your approval before writing or running anything. The review script embeds only PNG, JPEG, WebP and GIF files from inside the review folder.

## License

MIT

## Tests

```bash
python -m unittest discover tests
```
