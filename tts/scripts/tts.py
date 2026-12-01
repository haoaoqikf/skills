#!/usr/bin/env python
"""全局 TTS 技能入口。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tts_skill.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
