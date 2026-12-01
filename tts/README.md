# 全局 TTS 技能

用同一套命令朗读文本、创建已获授权的克隆音色，以及生成词级时间戳。Codex、Claude Code 和 DSH 可分别安装技能代码，共用本机的 Python 环境和模型。

| 后端 | 适用场景 | 数据流向 |
| --- | --- | --- |
| edge-tts | 在线音色、不同语言的朗读 | 朗读文本发送到在线语音服务；查询该后端的音色也需要联网 |
| Kokoro | 本地中文朗读，按需安装音色 | 恢复模型后在本机合成 |
| Qwen3-TTS | 使用自己的参考录音在本机克隆音色 | 参考音频、文本、来源与授权记录写入本机数据目录 |

## 环境

以下 PowerShell 命令在已安装的 `tts` 技能目录中运行。需要 Python 3.12；`imageio-ffmpeg` 提供音频转换工具。首次安装或更新依赖时执行以下命令。如果系统没有 `py` 启动器，将 `py -3.12` 换为本机 Python 3.12 的可执行路径。

```powershell
$ttsVenv = Join-Path $env:USERPROFILE '.tts\venv'
$ttsPython = Join-Path $ttsVenv 'Scripts\python.exe'
if (-not (Test-Path -LiteralPath $ttsPython)) {
    py -3.12 -m venv $ttsVenv
    if ($LASTEXITCODE -ne 0) { throw '创建 TTS 虚拟环境失败' }
}
& $ttsPython -m pip install -r .\requirements.txt
if ($LASTEXITCODE -ne 0) { throw '安装 TTS 依赖失败' }
& .\bin\tts.cmd doctor
```

`doctor` 默认显示所有后端的依赖、模型及本机音色状态。初装时本地模型会显示缺失。排查单个后端时可加 `--backend`；自动化就绪检查使用 `--strict`。严格检查通过返回 `0`，存在缺项返回 `1`。Edge 检查本机依赖和编码器，在线服务是否可用需另外实际连接。诊断输出可能含本机路径，普通诊断还可能列出个人音色名；分享日志前先删去这些信息。

```powershell
& .\bin\tts.cmd doctor --strict --backend edge-tts
```

## 快速使用

使用在线音色朗读一段可以发送给在线服务的文本。命令会打印输出文件的路径。

```powershell
& .\bin\tts.cmd say --backend edge-tts --voice zh-CN-XiaoxiaoNeural --text "你好。"
```

要在本机朗读中文，先恢复 Kokoro 模型和一个音色，然后检查并合成。

```powershell
& .\bin\tts.cmd models fetch --backend kokoro --voice zf_027 --download
& .\bin\tts.cmd doctor --strict --backend kokoro
& .\bin\tts.cmd say --backend kokoro --voice zf_027 --text "今天天气不错。"
```

Qwen3-TTS 需要先恢复模型，然后用自己有权使用的录音创建音色。`clone` 只在提供 `--text` 或 `--text-file` 时同时合成试听音频。完整命令见[使用示例](references/usage.md)。

## 数据布局

默认数据根目录为 `~/.tts`。设置 `TTS_HOME` 可以更改它，也可以在子命令前传入 `--data-root` 为本次运行指定目录。Windows 启动器始终使用 `%USERPROFILE%\.tts\venv` 中的 Python。

```text
~/.tts/
  venv/                          共享 Python 环境
  models/
    kokoro/registry.json         Kokoro 模型与音色下载清单
    kokoro/files/                Kokoro 模型、配置和音色文件
    qwen3-tts/registry.json      Qwen 下载清单与本机克隆音色登记
    files/qwen3-tts/model/       Qwen 模型与语音分词器
    files/qwen3-tts/aligner/     时间戳对齐模型
    files/qwen3-tts/voices/      用户导入的参考音频
  outputs/                       省略 --out 时的合成音频
```

恢复所需的资源、文件大小和 SHA-256 记录在 [Kokoro 模型清单](models/kokoro/registry.json)和 [Qwen3-TTS 模型清单](models/qwen3-tts/registry.json)。按清单准备本地缓存后，可设置 `M2V_TTS_CACHE` 并运行 `models fetch` 离线恢复。显式传入 `--download` 时才允许恢复命令联网；`HF_ENDPOINT` 与 `MODELSCOPE_ENDPOINT` 可覆盖各自下载端点。生成文件、个人音色档案和参考录音应保存在私有数据目录中。

## 许可与声音权利

模型权重和音色包由使用者按需下载。Kokoro-82M-v1.1-zh 及 Qwen3-TTS-12Hz-0.6B-Base 的上游模型标注 Apache-2.0，SYSTRAN faster-whisper-small 对齐模型标注 MIT。随技能提供[适用于 Kokoro 的 Apache-2.0](models/kokoro/licenses/Apache-2.0.txt)、[适用于 Qwen 的 Apache-2.0](models/qwen3-tts/licenses/Apache-2.0.txt)与[对齐模型的 MIT 许可](models/qwen3-tts/licenses/MIT.txt)。

使用参考录音克隆真实人物音色时，按实际授权填写 `--user-authorized`，并记录来源；发布录音或合成结果前确认授权覆盖相应用途。个人的声音授权原文和来源信息同样属于私有数据。[声音权利与留证](references/voice-rights.md)

## 排错

- **找不到 Python 或模块。** 从当前安装的技能目录按[环境设置](#环境)创建或更新共享环境，再执行 `doctor --strict --backend` 并指定后端名称。
- **本地模型或音色缺失。** 使用对应后端的 `models fetch` 恢复。检查具体 Kokoro 音色时同时传入 `--backend kokoro --voice zf_027`。
- **模型摘要不符。** 用 `models check` 查看失败条目，核对已有文件和下载清单，再从可信来源恢复相同版本。
- **Kokoro 或 Qwen 对齐不接受输入。** Kokoro 的数字与拉丁字母旁白可改写为中文；Qwen 的 `--align` 使用无数字、拉丁字母及空白的中文旁白，普通合成可省略该选项。
