---
name: tts
description: 本机通用 TTS 技能：用 edge-tts、Kokoro 或 Qwen3-TTS 合成语音、克隆音色、列出音色、校验或恢复本地模型。用户要求文字转语音、配音、朗读、声音克隆、音色列表或 TTS 模型管理时使用。
---

# 全局 TTS 技能

本技能独立于任何项目。先看 `doctor`，再用 `say` / `clone` / `voices` / `models` / `align`。

## 入口

从当前加载的这份技能目录运行，确保使用当前工具的代码：

```powershell
& .\bin\tts.cmd doctor
& .\bin\tts.cmd voices --backend kokoro
```

入口使用 `%USERPROFILE%\.tts\venv` 的共享 Python 环境。首次安装或环境缺失时，见[环境设置](README.md#环境)。以下命令从当前技能目录运行。

## 常用命令

```powershell
# 三个后端
& .\bin\tts.cmd say --backend edge-tts --voice zh-CN-XiaoxiaoNeural --text "在线音色"
& .\bin\tts.cmd say --backend kokoro --voice zf_027 --text "本地中文音色"
& .\bin\tts.cmd say --backend qwen3-tts --voice clone_myvoice --text "克隆音色"

# 音色与模型
& .\bin\tts.cmd voices --backend kokoro --json
& .\bin\tts.cmd models check
& .\bin\tts.cmd models fetch --backend qwen3-tts --download
```

本地后端需要先恢复模型，Qwen 合成还需先创建音色档案。克隆、导出词边界和已有音频对齐的完整命令见[使用示例](references/usage.md)。

## 规则

- 模型、音色与输出默认存放在 `~/.tts/`；可用 `TTS_HOME` 或 `--data-root` 覆盖数据目录。同步技能时仅复制代码、说明、依赖清单、模型登记和恢复脚本。
- 克隆真实人物音色必须有用户明确授权原文；不得用于冒充、诈骗或未经授权的对外发布。
- Edge 会把朗读文本发送给在线服务，查询 Edge 音色列表也会联网。需要在本机处理的文本使用已就绪的本地后端。
- Qwen3-TTS 的 `--align` 当前只接受纯中文旁白；不带 `--align` 时可尝试其他文本。
- Kokoro 只接受纯中文旁白；数字与拉丁字母会失败，改用 edge-tts 或改写文本。
- 输出默认 WAV 24 kHz 单声道；edge-tts 也支持 `.mp3`。
- 用 `doctor --strict --backend` 检查所选后端的本地就绪状态。模型缺失时从可信缓存恢复，或显式允许 `models fetch` 使用 `--download`。使用 Kokoro 合成还需指定要恢复的 `--voice`。
