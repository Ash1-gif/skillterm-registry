## What this adds or changes

<!-- One or two sentences. Link the issue if there is one: "Closes #12". -->

## Checklist

- [ ] The skill is `skills/<name>/SKILL.md` (plus optional `references/<topic>.md`), and the folder name equals the frontmatter `name`.
- [ ] `description` says what the tool is, when to use the skill, and the words that should trigger it (max 1,024 characters).
- [ ] `metadata.tool-version` names the version I checked the commands against, and `metadata.version` is set (bumped if I changed an existing skill).
- [ ] I ran the commands in the skill, and removed anything I couldn't verify.
- [ ] `python3 scripts/registry.py validate` passes.
- [ ] I didn't edit `index.json` (CI rebuilds it after merge).
- [ ] No secrets, and no instructions to fetch and run remote code.
- [ ] I wrote this skill or have the right to contribute it, and I license it under MIT.

## How I tested it

<!-- Agent and model, two or three prompts you tried, and the tool version. If you used `skillterm generate`, say what you changed by hand. -->
