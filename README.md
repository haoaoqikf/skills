# Skills

这是一组为 Codex、Claude Code 和 DeepSeek Harness（DSH）维护的个人技能。每个目录都是可单独安装的技能，入口为 `SKILL.md`。

| 技能 | 适用任务 |
| --- | --- |
| [code-development-standards](code-development-standards/SKILL.md) | 代码实现、工程检查和交付审查 |
| [directory-locator](directory-locator/SKILL.md) | 按名称或别名定位本机项目，并选择新仓库的目录 |
| [grilling](grilling/SKILL.md) | 通过逐轮提问梳理计划、假设和待定决策 |
| [project-documentation-management](project-documentation-management/SKILL.md) | 编写与维护项目 README、架构文档和 AGENTS.md |
| [skill-self-updater](skill-self-updater/SKILL.md) | 创建、更新或同步三个工具中的个人技能 |
| [software-testing](software-testing/SKILL.md) | 制定、实现与执行软件测试，验证关键业务链路 |
| [ssh-operations](ssh-operations/SKILL.md) | 通过本机 OpenSSH 操作已指定的服务器 |
| [tts](tts/README.md) | 用在线或本地后端朗读文本、克隆已获授权的音色 |

## 安装单个技能

安装 `code-development-standards` 时，将 `software-testing` 一并安装到同一个技能根目录，供开发技能引用。只做测试规划或验收时，可以单独安装 `software-testing`。

用 Git 克隆本仓库，在克隆目录的根部打开 PowerShell。下例把 `directory-locator` 安装到 Claude Code，只提取当前提交中的该技能。已有同名安装时脚本会停止，便于保留本机配置。按需修改前两行。

```powershell
$skillName = 'directory-locator'
$skillsRoot = Join-Path $env:USERPROFILE '.claude\skills'
$destination = Join-Path $skillsRoot $skillName
if (Test-Path -LiteralPath $destination) { throw "此技能已安装：$destination" }
if (-not (Test-Path -LiteralPath ".\$skillName\SKILL.md" -PathType Leaf)) {
    throw "请在仓库根目录运行，并检查技能名称：$skillName"
}
$archivePath = Join-Path ([IO.Path]::GetTempPath()) ("skills-" + [guid]::NewGuid() + ".zip")
try {
    git archive --format=zip "--output=$archivePath" HEAD -- $skillName
    if ($LASTEXITCODE -ne 0) { throw '无法从当前 Git 提交导出技能' }
    New-Item -ItemType Directory -Path $skillsRoot -Force -ErrorAction Stop | Out-Null
    Expand-Archive -LiteralPath $archivePath -DestinationPath $skillsRoot -ErrorAction Stop
    $licensePath = Join-Path $destination 'LICENSE'
    if (-not (Test-Path -LiteralPath $licensePath)) {
        $licenseText = git show HEAD:LICENSE
        if ($LASTEXITCODE -ne 0) { throw '无法读取本次提交的许可证' }
        $licenseText | Set-Content -LiteralPath $licensePath -Encoding utf8 -ErrorAction Stop
    }
    Get-Item -LiteralPath (Join-Path $destination 'SKILL.md')
} finally {
    if (Test-Path -LiteralPath $archivePath) { Remove-Item -LiteralPath $archivePath }
}
```

| 工具 | 本项目使用的用户级技能目录 |
| --- | --- |
| Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` |
| DeepSeek Harness（DSH） | `~/.dsh/skills` |

使用自定义技能目录时，把 `$skillsRoot` 改为该工具实际扫描的路径。在相应工具中打开新会话，按技能名发出请求。例如安装 `directory-locator` 后，可以说「使用 directory-locator 查找我的项目」，核对它是否读取了刚安装的 `SKILL.md`。TTS 还需安装 Python 依赖，详见 [TTS 环境设置](tts/README.md#环境)。

## 配置本机清单

在安装好的技能目录中按需创建以下文件。已有清单可以沿用。

| 技能 | 公开模板 | 本地文件及内容 |
| --- | --- | --- |
| directory-locator | [projects.example.yaml](directory-locator/references/projects.example.yaml) | 将模板复制为 `references/projects.yaml`，设置实际工作区根目录，替换或移除示例项目 |
| ssh-operations | [servers.example.md](ssh-operations/references/servers.example.md) | 将模板复制为 `references/servers.md`，填写 `~/.ssh/config` 中的别名和账号选择规则。直接指定 SSH 目标时可省略此表 |

仓库的 [.gitignore](.gitignore) 排除了真实项目表、主机表和常见语音输出。将单个技能复制到另一个 Git 仓库时，先在目标仓库设置匹配实际安装位置的忽略规则，再填写个人配置。例如目标仓库以 `ssh-operations/` 为根，其忽略项应为 `/references/servers.md`。可用 `git check-ignore -v -- <本地文件的仓库相对路径>` 核验规则。

## 许可证

本仓库的原创代码和文档采用 [MIT 许可证](LICENSE)。`grilling` 源自 Matt Pocock 的技能集，随附[上游 MIT 许可与署名](grilling/LICENSE)。单独再分发技能时，保留适用于该技能的许可证、版权声明与第三方许可。

TTS 仓库文件提供工具、模型下载清单与许可文本。Qwen3-TTS、Kokoro 和用于对齐的 faster-whisper 模型由使用者另行下载，分别遵循各自的许可。参考录音和克隆音色的使用范围取决于声音及录音权利人的授权。[TTS 许可与声音权利](tts/README.md#许可与声音权利)
