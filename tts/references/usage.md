# 用法与示例

以下 PowerShell 命令从已安装的 `tts` 技能目录运行。首次使用先完成[环境设置](../README.md#环境)。省略 `--out` 时，合成音频写入当前数据根目录下的 `outputs/`。显式传入的相对输出路径从运行命令的位置解析。

## 先检查

```powershell
& .\bin\tts.cmd doctor
& .\bin\tts.cmd doctor --strict --backend edge-tts
```

普通诊断显示本机目录、依赖版本、模型状态和音色信息。严格检查按所选后端验证依赖和本地资产，返回 `0` 表示该检查通过；对 Edge 的本机检查不访问在线服务。列出全部音色或 Edge 音色时会联网。查询 Kokoro、Qwen3-TTS 音色可以离线执行。

## 在线朗读

查询的 `--locale` 可以替换为所需地区。将返回的音色标识传给 `--voice`。朗读文本会发送给在线服务。

```powershell
& .\bin\tts.cmd voices --backend edge-tts --locale zh-CN
& .\bin\tts.cmd say --backend edge-tts --voice zh-CN-XiaoxiaoNeural --text "今天天气不错。"
```

## 本地中文朗读

音色名形如 `zf_027` 或 `zm_009`。将数字和拉丁字母改写成对应的中文读法。

```powershell
& .\bin\tts.cmd voices --backend kokoro --json
& .\bin\tts.cmd models fetch --backend kokoro --voice zf_027 --download
& .\bin\tts.cmd models check --backend kokoro --voice zf_027
& .\bin\tts.cmd say --backend kokoro --voice zf_027 --text "今天天气不错。"
```

## 克隆已获授权的音色

先恢复 Qwen 模型。准备一份获准使用的 WAV 录音，按提示输入文件路径、逐字稿和授权原文。`--name` 使用小写字母、数字和连字符；下例首次创建的音色编号为 `clone_myvoice`。

```powershell
& .\bin\tts.cmd models fetch --backend qwen3-tts --download
$refAudio = Read-Host '参考 WAV 录音的完整路径（不含引号）'
$refText = Read-Host '录音中的逐字文本'
$authorization = Read-Host '允许本次复用该音色的授权原文'
& .\bin\tts.cmd clone --name myvoice --ref-audio "$refAudio" --ref-text "$refText" --user-authorized "$authorization"
& .\bin\tts.cmd voices --backend qwen3-tts
& .\bin\tts.cmd say --backend qwen3-tts --voice clone_myvoice --text "这是一段试听。"
```

可用 `--source-platform`、`--source-url` 和 `--source-author` 补充真实来源。如果本机音色登记中有唯一的 `displayName`，也可用该名称指定 `--voice`。个人录音、授权原文及下载后的登记表留在本机。[声音权利与留证](voice-rights.md)

## 导出词级时间戳

`--words-out` 指定 JSON 路径。用 Edge 或 Qwen 在合成时导出时间戳，需同时添加 `--align`；Kokoro 会在合成时生成词边界。Qwen 的对齐输入应为中文旁白，去掉数字、拉丁字母和空白。以下示例将输出放入本机临时目录。

```powershell
$exampleDir = Join-Path ([IO.Path]::GetTempPath()) ('tts-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $exampleDir -ErrorAction Stop | Out-Null
$audio = Join-Path $exampleDir 'sample.wav'
$words = Join-Path $exampleDir 'sample.words.json'
& .\bin\tts.cmd say --backend qwen3-tts --voice clone_myvoice --text "带时间戳的文本。" --align --words-out "$words" --out "$audio"
```

已有音频也可单独对齐。下面的命令使用上例中的录音并另存结果。

```powershell
$aligned = Join-Path $exampleDir 'aligned.words.json'
& .\bin\tts.cmd align --audio "$audio" --text "带时间戳的文本。" --out "$aligned"
```

## 模型管理

```powershell
& .\bin\tts.cmd models check
& .\bin\tts.cmd models check --backend qwen3-tts
& .\bin\tts.cmd models fetch --backend qwen3-tts --download
& .\bin\tts.cmd models fetch --backend kokoro --voice zf_027 --download
```

`models check` 按登记的大小和摘要校验已有文件。离线恢复时用 `models fetch` 并提供符合登记的本地缓存。`--data-root` 放在子命令前，优先于 `TTS_HOME`。缓存结构与模型所在目录见[数据布局](../README.md#数据布局)。
