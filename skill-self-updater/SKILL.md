---
name: skill-self-updater
description: Use to create, update, rename, delete, or sync personal global skills across Codex, Claude Code, and DeepSeek Harness (DSH), or to decide whether a durable rule or workflow belongs in a skill.
---

# Skill Self Updater

1. **Update existing skills first.** Capture a rule or workflow when it is likely to be useful again and can be verified. Update the skill that owns it and create one only when no existing skill fits. Carry out explicit update requests. For improvements you identify on your own, propose a concrete change and wait for confirmation.
2. **Sync shared changes in the same task.** By default, compare and update the Codex, Claude Code, and DSH copies. Honor any narrower scope the user specifies. Apply the equivalent shared change and needed resources in each tool's format, preserving its metadata and entrypoints. Leave ambiguous conflicts intact and report them. Keep each installation’s private project and SSH inventories in place during updates, sync, renames, and deletions. Only their public examples are shared. Verify changed installations and add new public files to Git tracking where applicable.

See [Update rules](references/update-rules.md) for decision criteria, installation paths, and verification steps.
