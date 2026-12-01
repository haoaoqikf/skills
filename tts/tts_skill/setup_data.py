"""首次运行时把技能内的模型登记/许可复制到用户数据目录。

只补齐缺失文件，不覆盖已有的模型登记与克隆音色，避免把用户档案冲掉。
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
DATA_ROOT = Path(os.environ.get("TTS_HOME") or (Path.home() / ".tts"))


def ensure(data_root: Path | None = None) -> None:
    source = SKILL_ROOT / "models"
    data = data_root or DATA_ROOT
    target = data / "models"
    for backend in ("kokoro", "qwen3-tts"):
        src = source / backend
        if not src.is_dir():
            continue
        dst = target / backend
        dst.mkdir(parents=True, exist_ok=True)
        for name in ("registry.json", "fetch.py"):
            if (src / name).is_file() and not (dst / name).exists():
                shutil.copy2(src / name, dst / name)
        licenses = src / "licenses"
        if licenses.is_dir():
            destination = dst / "licenses"
            destination.mkdir(parents=True, exist_ok=True)
            for path in licenses.iterdir():
                if path.is_file() and not (destination / path.name).exists():
                    shutil.copy2(path, destination / path.name)
