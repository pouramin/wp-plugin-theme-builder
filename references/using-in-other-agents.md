# Using this skill in Claude, Codex and other agents

The skill is an open-standard skill folder: `SKILL.md` (with `name` + `description` front matter) plus `references/`, `scripts/`, `assets/`. Claude and OpenAI Codex both read this format; other agents can use it as plain instructions.

## Install

| Agent | How |
|---|---|
| **Claude Code** | Copy the folder to `~/.claude/skills/wp-plugin-theme-builder/` (all projects) or `<repo>/.claude/skills/wp-plugin-theme-builder/` (one repo). Restart/reload. Invoke by asking, or `/wp-plugin-theme-builder`. |
| **Claude (claude.ai / Desktop / Cowork)** | Settings → Skills → upload the zipped folder (`wp-plugin-theme-builder.zip`, folder at the zip root) or save it from the skill card Claude shows. Scripts run when code execution is enabled. |
| **OpenAI Codex (CLI, IDE, app)** | Copy the folder to `<repo>/.agents/skills/wp-plugin-theme-builder/` (repo scope) or your user skills directory (for example `~/.codex/skills/`, check the Codex docs for your version). Restart Codex if it does not appear. Invoke with `$wp-plugin-theme-builder` or let the description match the task. |
| **Other agents (Cursor, Gemini CLI, Copilot, Aider, Windsurf, ...)** | If the tool supports `AGENTS.md`/rules files, add the snippet below. Otherwise paste `SKILL.md` into the rules/instructions and keep the folder in the repo so the agent can open `references/` and run `scripts/`. |

Symlinks work well to keep one copy: `ln -s /path/to/wp-plugin-theme-builder ~/.codex/skills/wp-plugin-theme-builder`.

## AGENTS.md snippet (for agents without native skills)

```md
## WordPress work
For any WordPress plugin, theme, block, pattern or Elementor task, follow
`tools/wp-plugin-theme-builder/SKILL.md` and load only the reference files it names.
Always: scaffold from `scripts/scaffold.py`, ship English + Persian (fa_IR) translations with
`scripts/i18n_tool.py`, verify with `scripts/check_project.py`, package with `scripts/package_zip.py`.
```

## Portability notes

- Scripts: Python 3 standard library only. Optional: `php` (lint), `npm` (fetches the Vazirmatn font during the block-theme scaffold), WP-CLI/Composer (extra checks).
- Paths in `SKILL.md` use `$SKILL` for the skill folder; if the agent does not expand it, substitute the absolute path.
- Tool names differ between agents (Read/Write/Bash vs shell/apply_patch); the instructions only assume "read files, write files, run a command".
- Network may be restricted: the only network use is the optional font fetch and web research for current docs. Everything else works offline.
- Keep the folder name equal to the `name` field (`wp-plugin-theme-builder`).
- Optional companion: install `ui-ux-design-engine` (https://github.com/pouramin/ui-ux-design-engine) next to this skill to get design direction, tokens and visual checks. In agents without a skill-invocation tool, `references/design-hand-off.md` says which of its files to read.
