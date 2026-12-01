"""可选的按原文强制对齐：stable-ts + faster-whisper。"""
from __future__ import annotations

from pathlib import Path

from . import qwen3
from .errors import TTSError


def align_audio(models_dir: Path, audio: Path, text: str, language: str = "zh") -> list[dict]:
    """对已有音频与原文做强制对齐，返回词边界。"""
    aligner_dir = models_dir / "files" / "qwen3-tts" / "aligner"
    if not aligner_dir.is_dir():
        raise TTSError(
            f"对齐模型缺失：{aligner_dir}；"
            "请运行 tts models fetch --backend qwen3-tts --download")
    if not audio.is_file():
        raise TTSError(f"音频不存在：{audio}")
    try:
        import soundfile as sf
        import stable_whisper
    except ImportError as exc:  # pragma: no cover
        raise TTSError("对齐依赖未安装；请重新安装技能依赖") from exc
    duration = float(sf.info(str(audio)).duration)
    try:
        aligner = stable_whisper.load_faster_whisper(
            str(aligner_dir), device="cpu", compute_type="int8")
        return qwen3._align(aligner, audio, text, duration, language)
    except Exception as exc:
        raise TTSError(f"强制对齐失败：{exc}") from exc
