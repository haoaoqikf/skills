# Skill Update Rules

## Decide what to update

Use this workflow for explicit requests to create, update, rename, delete, or sync a personal global skill. Also use it when a rule or workflow could be reused, an existing skill's instructions no longer match observed use, or a new project, toolchain, or other item should be discoverable through a skill's registry.

1. Read candidate skills' `description`, workflow, relevant references, and tool-specific metadata. Use the copy the user is changing to identify the intended change. Confirm the correct owner before editing.
2. Capture a rule when it is likely to recur, grounded in verified evidence, and concrete enough to check. A reusable workflow should have stable inputs, steps, and a way to verify the result. Use an appropriate project document or memory for facts that belong there.
3. Update the existing skill when the change fits its responsibility or it owns the affected script, reference, asset, or registry. Extend a related skill when it can reasonably own the change. Create a new skill only when no existing one fits and the workflow has a specific trigger. Delete or rename a skill only when the user requests that operation.
4. For suggestions, state the target skill, files, proposed wording or data, reason for the change, and how to verify it. Wait for confirmation. A direct implementation request authorizes the equivalent shared change across the three tools unless the user specifies a narrower scope.

## Edit the skill package

- Preserve the existing skill's responsibility, tone, user-authored rules, and unrelated local changes. Keep `SKILL.md` concise and link to detailed references. Update the frontmatter `description` when the triggers change and align tool-specific metadata with the skill's purpose, including `agents/openai.yaml` where applicable to Codex.
- For a new skill, use the system `skill-creator` workflow when available. Include the entrypoint supported by each destination, typically `SKILL.md`, and any required metadata. Add references, scripts, assets, or auxiliary documentation only when the skill needs them to operate. Use the same skill name across destinations where supported.
- Maintain real project and server entries only in the affected installation’s local inventories, `directory-locator/references/projects.yaml` and `ssh-operations/references/servers.md`. Read the owning skill and its schema, verify entries with read-only checks, and ask for preference fields only when they cannot be inferred safely. For a project, verify its absolute path, Git status, available remote and default branch, aliases, and purpose. Keep these entries out of public examples and Git. For schema documentation, use fictitious data in `projects.example.yaml` or `servers.example.md` alongside the corresponding inventory.

## Synchronization

| Tool | Default user skill directory |
| --- | --- |
| Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` |
| DeepSeek Harness (DSH) | `~/.dsh/skills` |

These roots cover user-maintained global skills. Resolve `~` for the current user and check each in-scope tool’s effective configuration and home overrides before writing. Project skills and unrelated discovery roots such as `~/.agents/skills` are outside this sync. Edit generated, system, or plugin-bundled skills only when the user explicitly targets a writable copy.

1. **Compare before editing.** Check the in-scope copies, including links, Git state, and supported formats. Identify shared behavior and resources, tool-specific frontmatter, metadata, paths and integrations, and unrelated edits. Merge independent changes when the intent is clear. If shared instructions conflict and the intent is ambiguous, report the conflict and preserve the affected files. Use file timestamps only as context.
2. **Apply the requested operation.** Add or update shared instructions and resources in each destination's supported format. Keep tool-specific changes in the relevant copy. Recreate missing copies when the request calls for sync. For a requested shared deletion or rename, operate on the shared files in the corresponding installations and check for name collisions before renaming. Leave any directory containing a local inventory in place and report its location. A missing copy alone does not authorize deletion. If a tool lacks an equivalent feature, use supported features when they can preserve the behavior and report any remaining limitation.
3. **Keep installations independent.** Use ordinary files and directories. If migrating a legacy junction, verify its target and a staged physical copy before removing only the junction entry. Before moving or deleting, verify the exact target is inside the intended root and avoid traversing reparse points. Preserve repository metadata and unrelated edits.
4. **Copy only the skill package.** Sync shared instructions, source, references, templates, and needed lightweight assets. Include metadata and wrappers where they apply. For Git-managed skills, use tracked files and intended new source files as the package boundary after checking for tracked runtime data. During updates, sync, renames, and deletions, leave both local inventory files in their original paths. Never copy, overwrite, move, delete, or stage them as part of a package operation, even if an old installation tracks one in Git. Share only the fictitious `projects.example.yaml` and `servers.example.md` as inventory examples. Exclude `.git`, virtual environments, caches, model weights, private data, and outputs. Keep heavy dependencies outside the skill roots with configurable paths and documented setup and recovery. Keep needed lightweight model manifests, licenses, and restore scripts with the skill.

## Verification

- Validate each changed entrypoint and its frontmatter against the destination's naming, location, and format rules. For a compatible Codex skill, run `quick_validate.py <skill_directory>` from `skill-creator`. Check that `description` lists concrete triggers and all referenced files exist. For Codex metadata, quote the strings in `agents/openai.yaml` and use `$skill-name` in `default_prompt` when present.
- Check discovery or loading in each in-scope tool and verify that the shared change has equivalent behavior. Test affected entrypoints when relevant. Compare file hashes for resources intended to be byte-identical. For a shared deletion, verify that the targeted shared files were removed and any local inventories were preserved. Report material compatibility limits and unresolved conflicts.
- In a Git repository, add new files and record intended removals without staging unrelated changes. If the skill directory is outside Git, report that Git tracking does not apply.

This workflow runs when an agent applies the skill. When asked to reconcile edits made outside an agent, compare all affected copies and use the same sync and verification steps.
