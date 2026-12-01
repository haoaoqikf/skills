"""edge-tts 在线后端：无需本地模型，输出 WAV 或 MP3。"""
from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

from .errors import TTSError


def _ffmpeg() -> str:
    try:
        import imageio_ffmpeg
    except ImportError as exc:  # pragma: no cover - 依赖缺失
        raise TTSError("缺少 imageio-ffmpeg；请重新安装技能依赖") from exc
    return imageio_ffmpeg.get_ffmpeg_exe()


def _to_wav(mp3: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        [_ffmpeg(), "-y", "-v", "error", "-i", str(mp3),
         "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", str(output)],
        capture_output=True, text=True)
    if result.returncode != 0:
        raise TTSError(f"edge-tts 音频转换失败：{result.stderr.strip()}")


async def _stream(text: str, voice: str, rate: str, mp3: Path, *, align: bool) -> list[dict]:
    import edge_tts

    words: list[dict] = []
    request = edge_tts.Communicate(
        text, voice, rate=rate, boundary="WordBoundary",
        connect_timeout=10, receive_timeout=30)
    with mp3.open("wb") as stream:
        async with asyncio.timeout(120):
            async for event in request.stream():
                if event["type"] == "audio":
                    stream.write(event["data"])
                elif event["type"] == "WordBoundary" and align:
                    words.append({
                        "text": event["text"],
                        "start": event["offset"] / 10_000_000,
                        "end": (event["offset"] + event["duration"]) / 10_000_000,
                    })
    return words


def synthesize(text: str, voice: str, rate: str, output: Path, *, align: bool = True) -> list[dict]:
    """合成文本。输出为 .mp3 时保留在线音频；其他扩展名写 24 kHz 单声道 WAV。"""
    if not text.strip():
        raise TTSError("文本为空")
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    mp3 = output if output.suffix.lower() == ".mp3" else output.with_suffix(".edge.mp3")
    try:
        words = asyncio.run(_stream(text, voice, rate, mp3, align=align))
    except ImportError as exc:
        raise TTSError("edge-tts 未安装；请重新安装技能依赖") from exc
    except Exception as exc:
        mp3.unlink(missing_ok=True)
        raise TTSError(f"edge-tts 合成失败：{exc}") from exc
    if output.suffix.lower() != ".mp3":
        _to_wav(mp3, output)
        mp3.unlink(missing_ok=True)
    return words


async def _list() -> list[dict]:
    import edge_tts
    return await edge_tts.list_voices()


def voice_names(locale: str = "zh-CN") -> list[dict]:
    """列出在线音色；locale=all 返回全部区域。"""
    try:
        voices = asyncio.run(_list())
    except Exception as exc:
        raise TTSError(f"无法获取 edge-tts 音色（需要联网）：{exc}") from exc
    selected = voices if locale == "all" else [
        v for v in voices if str(v.get("Locale", "")).lower().startswith(locale.lower())]
    return [{
        "voice": v.get("ShortName"),
        "gender": v.get("Gender", ""),
        "locale": v.get("Locale", ""),
        "categories": (v.get("VoiceTag") or {}).get("ContentCategories") or [],
        "personalities": (v.get("VoiceTag") or {}).get("VoicePersonalities") or [],
    } for v in selected]
