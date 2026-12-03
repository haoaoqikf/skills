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
  给 AI 编程代理用的可复用技能集。一套 Markdown 目录，同时适用于 <b>Codex</b>、<b>Claude Code</b> 与 <b>DeepSeek Harness（DSH）</b>。
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a>
</p>

## 为什么用它

- **安装即用。** 每个目录都是一份自包含的 `SKILL.md`，复制到工具的技能目录就生效，不需要构建步骤、第三方依赖或常驻进程。
- **一套内容，三个工具。** 同一份技能同时供 Codex、Claude Code 和 DSH 使用；共享规则，各工具保留自己的元数据和入口。
- **私有配置留在本机。** 真实项目清单和主机清单被 [.gitignore](.gitignore) 排除，仓库里只有可公开的示例模板。
- **可审阅、可修改。** 全部是 Markdown 和少量脚本，没有黑盒；改一句话就能调整代理的行为。

## 技能一览

### 工程开发

| 技能 | 做什么 | 触发场景 |
| --- | --- | --- |
| [`code-development-standards`](code-development-standards/SKILL.md) | 模块化、可审查、可验证的开发标准；交付前强制审查，输出发现、验证结果、逻辑与性能影响、剩余风险和 0–100 质量分 | 实现功能、修复缺陷、重构，或单独做代码审查 |
| [`software-testing`](software-testing/SKILL.md) | 测试方案、单元与集成测试、端到端业务验收、AI 行为评测和性能测量 | 设计、实现或运行测试 |

### 思考与文档

| 技能 | 做什么 | 触发场景 |
| --- | --- | --- |
| [`grilling`](grilling/SKILL.md) | 用设计树逐轮追问，把计划中的假设和待定决策挖出来 | 动手前想透方案，或想压力测试某个决定 |
| [`project-documentation-management`](project-documentation-management/SKILL.md) | 明确 README、ARCHITECTURE、FRONTEND、PLANS、AGENTS 的职能、格式、位置和维护边界；架构文档追求最小而完整的全局认知 | 新建、整理或同步项目核心文档 |
| [`skill-self-updater`](skill-self-updater/SKILL.md) | 创建、更新、重命名、同步三个工具中的个人技能，并判断规则该不该写进技能 | 新增规则、改进技能或跨工具同步 |

### 环境与媒体

| 技能 | 做什么 | 触发场景 |
| --- | --- | --- |
| [`directory-locator`](directory-locator/SKILL.md) | 按项目名、别名或意图把任务路由到真实本地目录 | 定位、打开、切换项目，或决定新仓库放在哪 |
| [`ssh-operations`](ssh-operations/SKILL.md) | 复用本机 OpenSSH 与 SSH 配置操作服务器 | 远程执行命令、查看日志、传输文件、排查连接 |
| [`tts`](tts/README.md) | 用 edge-tts、Kokoro 或 Qwen3-TTS 合成语音、克隆已授权音色 | 文字转语音、配音、朗读、音色与模型管理 |

## 快速开始

把选中的技能目录复制到目标工具的技能目录，新开一个会话即可按名称触发。

```powershell
git clone https://github.com/haoaoqikf/skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item -Recurse .\skills\directory-locator "$env:USERPROFILE\.claude\skills\"
```

安装 `code-development-standards` 时，将 `software-testing` 一并安装到同一个技能根目录，供开发技能引用。只做测试规划或验收时，可以单独安装 `software-testing`。

<details>
<summary><b>可复现的完整安装脚本</b>（只导出当前提交，已有同名安装时停止，并补上 LICENSE）</summary>

在克隆目录的根部打开 PowerShell 后运行。下例把 `directory-locator` 安装到 Claude Code；按需修改前两行。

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

</details>

### 各工具的技能目录

| 工具 | 用户级技能目录 |
| --- | --- |
| Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` |
| DeepSeek Harness（DSH） | `~/.dsh/skills` |

使用自定义技能目录时，把 `$skillsRoot` 改为该工具实际扫描的路径。在相应工具中打开新会话，按技能名发出请求。例如安装 `directory-locator` 后，可以说「使用 directory-locator 查找我的项目」，核对它是否读取了刚安装的 `SKILL.md`。TTS 还需安装 Python 依赖，详见 [TTS 环境设置](tts/README.md#环境)。

## 用起来是什么样

```text
你：使用 directory-locator 查找 payment-service
代理：从项目清单解析到 payment-service
      → ~/work/first-party/payment-service
```

示例中的项目名和目录是虚构的；真实项目和路径来自本机清单，不会进入仓库。

## 配置本机清单

需要私有清单的技能按下表准备本地文件，仓库只提供示例模板。

| 技能 | 公开模板 | 本地文件及内容 |
| --- | --- | --- |
| directory-locator | [projects.example.yaml](directory-locator/references/projects.example.yaml) | 将模板复制为 `references/projects.yaml`，设置实际工作区根目录，替换或移除示例项目 |
| ssh-operations | [servers.example.md](ssh-operations/references/servers.example.md) | 将模板复制为 `references/servers.md`，填写 `~/.ssh/config` 中的别名和账号选择规则。直接指定 SSH 目标时可省略此表 |

将单个技能复制到另一个 Git 仓库时，先在目标仓库设置匹配实际安装位置的忽略规则，再填写个人配置。例如目标仓库以 `ssh-operations/` 为根，其忽略项应为 `/references/servers.md`。可用 `git check-ignore -v -- <本地文件的仓库相对路径>` 核验规则。

## 许可证

本仓库的原创代码和文档采用 [MIT 许可证](LICENSE)。`grilling` 源自 Matt Pocock 的技能集，随附[上游 MIT 许可与署名](grilling/LICENSE)。单独再分发技能时，保留适用于该技能的许可证、版权声明与第三方许可。

TTS 仓库文件提供工具、模型下载清单与许可文本。Qwen3-TTS、Kokoro 和用于对齐的 faster-whisper 模型由使用者另行下载，分别遵循各自的许可。参考录音和克隆音色的使用范围取决于声音及录音权利人的授权。[TTS 许可与声音权利](tts/README.md#许可与声音权利)
