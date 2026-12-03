<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
    <img src="assets/banner-light.svg" alt="skills — reusable agent skills for Codex, Claude Code and DSH">
  </picture>
</p>

<p align="center">
  <img src="assets/badge-license.svg" alt="License: MIT" height="20">
  <img src="assets/badge-skills.svg" alt="8 skills" height="20">
  <img src="assets/badge-platforms.svg" alt="3 platforms" height="20">
  <img src="assets/badge-format.svg" alt="Format: Markdown" height="20">
</p>

<p align="center">
  Reusable skills for AI coding agents. One set of Markdown directories, works with <b>Codex</b>, <b>Claude Code</b> and <b>DeepSeek Harness (DSH)</b>.
</p>

<p align="center">
  <a href="README.en.md">English</a> · <a href="README.md">简体中文</a>
</p>

## Why this repo

- **Install and go.** Every directory is a self-contained `SKILL.md`. Copy it into your tool's skills directory and it works — no build step, no third-party dependencies, no background service.
- **One copy, three tools.** The same skills serve Codex, Claude Code and DSH. Rules are shared; each tool keeps its own metadata and entrypoint.
- **Private config stays local.** Real project and host inventories are excluded by [.gitignore](.gitignore). Only public example templates ship with the repo.
- **Auditable and editable.** Everything is Markdown plus a little scripting. No black boxes — change one line to change how your agent behaves.

## Skills

### Engineering

| Skill | What it does | Use it when |
| --- | --- | --- |
| [`code-development-standards`](code-development-standards/SKILL.md) | Modular, reviewable, verifiable development standards; mandatory pre-delivery review producing findings, verification results, logic and performance impact, remaining risks and a 0–100 quality score | Implementing features, fixing defects, refactoring, or reviewing code on its own |
| [`software-testing`](software-testing/SKILL.md) | Test plans, unit and integration tests, end-to-end business acceptance, AI behavior evaluation and performance measurement | Designing, implementing or running tests |

### Thinking and docs

| Skill | What it does | Use it when |
| --- | --- | --- |
| [`grilling`](grilling/SKILL.md) | Relentless round-by-round questioning along a design tree, surfacing assumptions and open decisions | You want a plan stress-tested before building |
| [`project-documentation-management`](project-documentation-management/SKILL.md) | Defines the role, format, location and boundaries of README, ARCHITECTURE, PLANS and AGENTS docs, keeping architecture docs minimal but complete | Creating, cleaning up or syncing core project docs |
| [`skill-self-updater`](skill-self-updater/SKILL.md) | Creates, updates, renames and syncs personal skills across all three tools, and decides whether a rule belongs in a skill | Adding rules, improving skills, or syncing across tools |

### Environment and media

| Skill | What it does | Use it when |
| --- | --- | --- |
| [`directory-locator`](directory-locator/SKILL.md) | Routes a task to a real local directory by project name, alias or intent | Locating, opening or switching projects, or choosing where a new repo goes |
| [`ssh-operations`](ssh-operations/SKILL.md) | Operates servers through your local OpenSSH and SSH config | Running remote commands, reading logs, transferring files, debugging connections |
| [`tts`](tts/README.md) | Text-to-speech with edge-tts, Kokoro or Qwen3-TTS, plus cloning of authorized voices | Narration, dubbing, voice and model management |

## Quick start

Copy the skill directory you want into your tool's skills directory, then start a new session and invoke it by name.

```powershell
git clone https://github.com/haoaoqikf/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item -Recurse .\skills\directory-locator "$env:USERPROFILE\.claude\skills\"
```

When installing `code-development-standards`, install `software-testing` into the same skills root — the development skill references it. Install `software-testing` alone if you only need test planning or acceptance.

<details>
<summary><b>Full reproducible install script</b> (exports only the current commit, stops on an existing install, adds the LICENSE)</summary>

Run this from the root of the clone in PowerShell. The example installs `directory-locator` into Claude Code; adjust the first two lines as needed.

```powershell
$skillName = 'directory-locator'
$skillsRoot = Join-Path $env:USERPROFILE '.claude\skills'
$destination = Join-Path $skillsRoot $skillName
if (Test-Path -LiteralPath $destination) { throw "Skill already installed: $destination" }
if (-not (Test-Path -LiteralPath ".\$skillName\SKILL.md" -PathType Leaf)) {
    throw "Run this from the repository root and check the skill name: $skillName"
}
$archivePath = Join-Path ([IO.Path]::GetTempPath()) ("skills-" + [guid]::NewGuid() + ".zip")
try {
    git archive --format=zip "--output=$archivePath" HEAD -- $skillName
    if ($LASTEXITCODE -ne 0) { throw 'Could not export the skill from the current Git commit' }
    New-Item -ItemType Directory -Path $skillsRoot -Force -ErrorAction Stop | Out-Null
    Expand-Archive -LiteralPath $archivePath -DestinationPath $skillsRoot -ErrorAction Stop
    $licensePath = Join-Path $destination 'LICENSE'
    if (-not (Test-Path -LiteralPath $licensePath)) {
        $licenseText = git show HEAD:LICENSE
        if ($LASTEXITCODE -ne 0) { throw 'Could not read the LICENSE from this commit' }
        $licenseText | Set-Content -LiteralPath $licensePath -Encoding utf8 -ErrorAction Stop
    }
    Get-Item -LiteralPath (Join-Path $destination 'SKILL.md')
} finally {
    if (Test-Path -LiteralPath $archivePath) { Remove-Item -LiteralPath $archivePath }
}
```

</details>

### Skill directories by tool

| Tool | User-level skills directory |
| --- | --- |
| Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` |
| DeepSeek Harness (DSH) | `~/.dsh/skills` |

With a custom skills directory, point `$skillsRoot` at the path your tool actually scans. Open a new session in that tool and ask by skill name. After installing `directory-locator`, for example, try "use directory-locator to find my project" and check that it read the skill you just installed. TTS also needs Python dependencies — see [TTS setup](tts/README.md#环境).

## What it looks like

```text
You: use directory-locator to find payment-service
Agent: resolved payment-service from the project inventory
       → ~/work/first-party/payment-service
```

The project name and path above are fictional. Your real projects and paths come from a local inventory and never enter the repo.

## Local inventories

Skills that need a private inventory read a local file; the repo only ships example templates.

| Skill | Public template | Local file and contents |
| --- | --- | --- |
| directory-locator | [projects.example.yaml](directory-locator/references/projects.example.yaml) | Copy the template to `references/projects.yaml`, set your real workspace root, then replace or remove the sample projects |
| ssh-operations | [servers.example.md](ssh-operations/references/servers.example.md) | Copy the template to `references/servers.md` and fill in the aliases from `~/.ssh/config` plus account selection rules. Omit the table when you name SSH targets directly |

When copying a single skill into another Git repository, first set ignore rules that match the real install location, then write your personal config. If the target repo's root is `ssh-operations/`, for example, its ignore entry should be `/references/servers.md`. Verify a rule with `git check-ignore -v -- <repo-relative path>`.

## License

Original code and documentation in this repository are under the [MIT License](LICENSE). `grilling` derives from Matt Pocock's skill collection and ships with the [upstream MIT license and attribution](grilling/LICENSE). When redistributing an individual skill, keep the license, copyright notices and third-party terms that apply to it.

The TTS files include tool, model download list and license texts. Qwen3-TTS, Kokoro and the faster-whisper model used for alignment are downloaded separately by the user, each under its own license. What you may do with reference recordings and cloned voices depends on the authorization from the voice and recording rights holders. [TTS licenses and voice rights](tts/README.md#许可与声音权利)
