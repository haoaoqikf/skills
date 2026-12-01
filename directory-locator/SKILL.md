---
name: directory-locator
description: Use when a task needs to locate a local project directory by alias, business name, workflow name, or intent before continuing, or choose the default location for a new repository. Trigger for locating, opening, switching to, or working inside a registered project, with new repositories placed under the configured first-party directory by default and existing projects discovered across both first-party and third-party directories.
---

# Directory Locator

Use this skill as a lightweight routing step before file, shell, Git, or project work. It maps human project names and aliases to real local directories.

## Project Roots

Read `workspace_root` from the local registry. Treat `first-party` and `third-party` as its two child directories.

- Store user-owned or user-developed repositories under `<workspace_root>/first-party`.
- Store externally maintained repositories under `<workspace_root>/third-party`.
- When locating a project that has no registry match, check both category roots for a matching directory before reporting that the project is not registered.
- When another task has authorized creation of a new repository and the user did not specify a path, use `<workspace_root>/first-party/<repository-name>`.
- A path explicitly supplied by the user always overrides this default.
- Verify the root exists and the target path does not conflict with an existing unrelated directory before using it.
- This skill chooses or locates the path; it does not independently authorize creating, moving, or deleting project files.

## Registry

Keep machine-specific paths and project mappings in `references/projects.yaml`. For initial setup, copy [the example registry](references/projects.example.yaml) to that path, set `workspace_root` to a real absolute path, and replace or remove the sample entry. Use the example only as a template.

Registries that contain only `projects` still support lookup by their recorded paths. If category search or a new-repository default needs a root, an older registry can supply it when its recorded paths all have the same parent above `first-party` or `third-party`. If the root is missing or ambiguous, ask for it when needed. An explicit target path can be used directly.

Load the local registry when:

- The user asks where a project is.
- The user names a project by alias, workflow, or business purpose.
- Another skill or task needs the correct `workdir` before acting.
- You need to add or update a directory mapping.

## Workflow

1. Read `references/projects.yaml` if it exists. If it is missing, use an explicit path from the request or ask for the workspace root or project path needed for the task.
2. Match the request against `id`, `display_name`, `aliases`, and `purpose`.
3. Prefer exact alias matches over fuzzy purpose matches.
4. If nothing matches, look for a matching project directory under `<workspace_root>/first-party` and `<workspace_root>/third-party`.
5. Verify the chosen `path` exists before using it.
6. If `repo: true`, verify `.git` exists before Git operations.
7. Use the matched or discovered path as the `workdir` for follow-up shell, Git, or file operations.
8. For an authorized new repository with no explicit path, resolve its target to `<workspace_root>/first-party/<repository-name>`.

## Response Rules

- If the user only asks for the location, return the absolute path, purpose, and any useful subdirectory hint.
- If the user asks to perform work in the project, continue with that path as `workdir`.
- If multiple projects match, list candidates and recommend the strongest match instead of guessing.
- If no registry entry matches but a matching directory exists under either category root, report that it was discovered there and suggest registering it.
- If neither the registry nor the category roots contain a match, say it is not registered or present and suggest adding an entry after the project is created.
- Do not create, move, delete, or edit project files merely because this skill matched. This skill locates directories; other task logic decides whether to mutate files.
