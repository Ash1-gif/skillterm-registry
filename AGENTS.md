# AGENTS.md

Guidance for coding agents working in this repository.

## What this is

The community registry for [skillterm](https://github.com/agentskillspro/skillterm): Agent Skills that teach coding agents to use popular CLIs. Each skill is `skills/<name>/SKILL.md` plus optional `references/<topic>.md`. `scripts/registry.py` validates skills and builds `index.json`, which `skillterm search` and `skillterm install` read.

## Commands

```sh
pip install pyyaml==6.0.2
python3 scripts/registry.py validate      # what CI runs on every PR
```

`python3 scripts/registry.py build --commit <sha> --repo agentskillspro/skillterm-registry` writes `index.json`; only CI runs it, on `main`.

## Conventions

- Folder name = frontmatter `name` = the command's name.
- `description` (max 1,024 characters) says what the tool is, when to use the skill, and lists trigger words ("Triggers on: ...").
- `metadata` carries `version`, `tool-version`, `generated`, `generator`, `argument-hint` and `tags`, as in `skills/jq/SKILL.md`.
- `SKILL.md` stays under about 500 lines; detail goes in `references/`.
- Every command in a skill has been checked against the version named in `tool-version`.

## Don't

- Don't edit `index.json`; CI regenerates it with file hashes pinned to the merge commit.
- Don't add files other than `SKILL.md` and `references/*.md`.
- Don't include commands you haven't verified, or anything that fetches and runs remote code.

## Picking work

Issues labelled `agent-ready` name the files and say when the work is done. Skill ideas are labelled `skill-request`. All open work is on the [AgentSkillsPro roadmap board](https://github.com/orgs/agentskillspro/projects/1). See [CONTRIBUTING.md](CONTRIBUTING.md).
