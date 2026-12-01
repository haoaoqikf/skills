"""全局 TTS 技能命令行。"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from importlib import import_module
from pathlib import Path

from . import align, edge, kokoro, qwen3
from .errors import TTSError

SKILL_ROOT = Path(__file__).resolve().parent.parent
DATA_ROOT = Path(os.environ.get("TTS_HOME") or (Path.home() / ".tts"))
MODELS = DATA_ROOT / "models"
KOKORO = MODELS / "kokoro"
QWEN = MODELS
NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DOCTOR_PACKAGES = {
    "edge-tts": ("edge-tts", "imageio-ffmpeg"),
    "kokoro": ("kokoro", "misaki", "cn2an", "torch", "numpy"),
    "qwen3-tts": ("qwen-tts", "stable-ts", "faster-whisper", "torch", "transformers",
                  "librosa", "numpy", "soundfile"),
}


def _json(value) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def _versions(names=("edge-tts", "kokoro", "misaki", "qwen-tts", "stable-ts",
                     "faster-whisper", "torch", "torchaudio", "transformers")) -> dict:
    import importlib.metadata as metadata
    result = {}
    for name in names:
        try:
            result[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            result[name] = "missing"
    return result


def _duration(path: Path) -> float:
    try:
        import soundfile as sf
        return float(sf.info(str(path)).duration)
    except Exception:
        return 0.0


def _text(args) -> str:
    if args.text is not None and args.text_file:
        raise TTSError("--text 与 --text-file 只能给一个")
    if args.text_file:
        return Path(args.text_file).read_text(encoding="utf-8").strip()
    if args.text is None:
        raise TTSError("请用 --text 或 --text-file 提供文本")
    return args.text.strip()


def _out(value: str | None, suffix: str = ".wav") -> Path:
    if value:
        return Path(value).expanduser().resolve()
    DATA_ROOT.joinpath("outputs").mkdir(parents=True, exist_ok=True)
    return (DATA_ROOT / "outputs" / f"tts-{datetime.now():%Y%m%d-%H%M%S}{suffix}").resolve()


def _words_out(value: str | None, audio: Path, words: list[dict]) -> None:
    if not value:
        return
    path = Path(value).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"words": words}, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    print(f"词边界：{path}")


def _fetch_script(backend: str) -> Path:
    if backend == "kokoro":
        return KOKORO / "fetch.py"
    if backend == "qwen3-tts":
        return SKILL_ROOT / "models" / "qwen3-tts" / "fetch.py"
    raise TTSError(f"不支持的模型后端：{backend}")


def _run_fetch(backend: str, *, check: bool, download: bool, voice: str | None,
               quiet: bool = False) -> int:
    script = _fetch_script(backend)
    if not script.is_file():
        raise TTSError(f"模型恢复入口缺失：{script}")
    flag = "--check" if check else "--download" if download else "--restore"
    command = [sys.executable, "-X", "utf8", str(script), flag]
    if backend == "qwen3-tts":
        command += ["--models-root", str(MODELS)]
    if voice:
        command += ["--voice", voice]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    if not quiet:
        if result.stdout.strip():
            print(result.stdout.strip())
        if result.stderr.strip():
            print(result.stderr.strip(), file=sys.stderr)
    if result.returncode != 0:
        raise TTSError(result.stderr.strip() or result.stdout.strip() or "模型检查失败")
    return result.returncode


def _check_backend_imports(backend: str) -> None:
    if backend == "edge-tts":
        if not callable(getattr(import_module("edge_tts"), "Communicate", None)):
            raise TTSError("edge-tts 缺少合成入口 Communicate")
        subprocess.run([edge._ffmpeg(), "-version"], check=True, timeout=10,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    elif backend == "kokoro":
        import_module("cn2an")
        import_module("numpy")
        kokoro._import_backend()
    else:
        import_module("numpy")
        import_module("soundfile")
        qwen3._import_backend()


def _doctor_voices(backend: str, strict: bool) -> None:
    if backend == "kokoro":
        voices = kokoro.voice_names()
        installed = len(list((KOKORO / "files" / "voices").glob("*.pt")))
        print(f"Kokoro 音色：登记 {len(voices)}，已安装 {installed}")
        if strict:
            print(f"Kokoro 有效音色：{kokoro.verified_installed_voice(KOKORO)}")
    elif strict:
        registry = qwen3._load_registry(QWEN)
        required = {"model", "config", "speech-tokenizer", "tokenizer", "aligner"}
        missing = required.difference(entry["role"] for entry in registry["files"])
        if missing:
            raise TTSError(f"Qwen3-TTS 模型登记缺少组件：{', '.join(sorted(missing))}")
        qwen3.model_directories(QWEN, registry)
        print(f"Qwen3-TTS 克隆音色：{len(registry['voices'])}")
    else:
        clones = qwen3.voice_names(QWEN)
        print(f"Qwen3-TTS 克隆音色：{len(clones)}")
        for clone in clones:
            print(f"  {clone.get('displayName', clone['voice'])}")


def cmd_doctor(args) -> int:
    print(f"数据目录：{DATA_ROOT}")
    print(f"技能目录：{SKILL_ROOT}")
    print("依赖：")
    backends = tuple(DOCTOR_PACKAGES) if args.backend == "all" else (args.backend,)
    if args.backend == "all" and not args.strict:
        versions = _versions()
    else:
        names = dict.fromkeys(name for backend in backends for name in DOCTOR_PACKAGES[backend])
        versions = _versions(names)
    for name, version in versions.items():
        print(f"  {name:<16} {version}")
    failed = "missing" in versions.values()
    if args.strict:
        for backend in backends:
            try:
                _check_backend_imports(backend)
            except Exception as exc:
                print(f"  {backend} 运行依赖：{exc}", file=sys.stderr)
                failed = True
    model_backends = [backend for backend in backends if backend != "edge-tts"]
    if model_backends:
        print("模型：")
    for backend in model_backends:
        try:
            _run_fetch(backend, check=True, download=False, voice=None, quiet=False)
        except Exception as exc:
            print(f"  {backend}: {exc}")
            failed = True
    for backend in model_backends:
        try:
            _doctor_voices(backend, args.strict)
        except Exception as exc:
            label = "Kokoro 音色" if backend == "kokoro" else "Qwen3-TTS 克隆音色"
            print(f"{label}：{exc}")
            failed = True
    return int(args.strict and failed)


def cmd_voices(args) -> int:
    backends = ["edge-tts", "kokoro", "qwen3-tts"] if args.backend == "all" else [args.backend]
    result: dict[str, list] = {}
    errors = []
    for backend in backends:
        try:
            if backend == "edge-tts":
                result[backend] = edge.voice_names(args.locale)
            elif backend == "kokoro":
                values = []
                for item in kokoro.voice_names():
                    installed = (KOKORO / "files" / "voices" / f"{item['voice']}.pt").is_file()
                    values.append({**item, "installed": installed, "backend": backend})
                result[backend] = values
            else:
                values = []
                for item in qwen3.voice_names(QWEN):
                    values.append({**item, "installed": True, "backend": backend})
                result[backend] = values
        except Exception as exc:
            errors.append(f"{backend}: {exc}")
    if args.json:
        _json({"backends": result, "errors": errors})
    else:
        for backend, values in result.items():
            print(f"[{backend}] {len(values)} 个")
            for item in values:
                extra = ""
                if backend == "kokoro":
                    extra = "installed" if item.get("installed") else "not-installed"
                elif backend == "qwen3-tts":
                    extra = item.get("categories", [""])[0] if item.get("categories") else ""
                name = item.get("displayName", item.get("voice", ""))
                print(f"  {name:<38} {item.get('gender', ''):<7} {extra}")
        for error in errors:
            print(f"[warning] {error}", file=sys.stderr)
    return 1 if errors and len(errors) == len(backends) else 0


def cmd_say(args) -> int:
    text = _text(args)
    output = _out(args.out)
    words: list[dict] = []
    if args.backend == "edge-tts":
        words = edge.synthesize(text, args.voice, args.rate, output, align=args.align)
    elif args.backend == "kokoro":
        words = kokoro.synthesize(text, args.voice, args.rate, output, models_dir=KOKORO)
    elif args.backend == "qwen3-tts":
        words = qwen3.synthesize(text, args.voice, args.rate, output,
                                 models_dir=QWEN, align=args.align)
    else:
        raise TTSError(f"不支持的后端：{args.backend}")
    print(f"输出：{output}（{_duration(output):.2f}s）")
    if args.words_out:
        _words_out(args.words_out, output, words)
    return 0


def _atomic_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def cmd_clone(args) -> int:
    if not NAME.fullmatch(args.name or ""):
        raise TTSError("--name 只能使用小写字母、数字和连字符，例如 myvoice")
    if not Path(args.ref_audio).is_file():
        raise TTSError(f"参考音频不存在：{args.ref_audio}")
    if not args.ref_text.strip():
        raise TTSError("--ref-text 不能为空")
    if not args.user_authorized.strip():
        raise TTSError("声音克隆必须用 --user-authorized 提供用户明确授权的原文")
    registry_path = QWEN / "qwen3-tts" / "registry.json"
    try:
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise TTSError(f"Qwen3-TTS 模型登记无法读取：{exc}") from exc
    registry.setdefault("voices", [])
    voice = f"clone_{args.name}"
    existing = next((v for v in registry["voices"] if v.get("voice") == voice), None)
    if existing and not args.force:
        raise TTSError(f"音色 {voice} 已存在；需要替换请加 --force")

    target = QWEN / "files" / "qwen3-tts" / "voices" / f"{args.name}.wav"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(args.ref_audio), target)
    data = target.read_bytes()
    entry = {
        "voice": voice,
        "gender": args.gender or "",
        "refAudio": f"qwen3-tts/voices/{args.name}.wav",
        "refText": args.ref_text.strip(),
        "language": args.language,
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "source": {
            "platform": args.source_platform or "user-provided",
            "url": args.source_url or "",
            "author": args.source_author or "",
        },
        "authorization": {
            "userAuthorized": True,
            "statement": args.user_authorized.strip(),
            "scope": "全局 TTS 技能；仅用于用户指定用途",
            "licenseStatus": "未确认；用户需自行确认参考音频权利",
            "thirdPartyRisk": "参考音色可能来自第三方；不得用于冒充或未经授权的对外发布",
        },
    }
    if existing and "displayName" in existing:
        entry["displayName"] = existing["displayName"]
    registry["voices"] = [v for v in registry["voices"] if v.get("voice") != voice] + [entry]
    _atomic_json(registry_path, registry)
    print(f"音色档案：{voice} -> {target}")

    if args.text is None and not args.text_file:
        return 0
    text = _text(args)
    output = _out(args.out)
    words = qwen3.synthesize(text, voice, args.rate, output,
                             models_dir=QWEN, align=args.align)
    print(f"输出：{output}（{_duration(output):.2f}s）")
    if args.words_out:
        _words_out(args.words_out, output, words)
    return 0


def cmd_models(args) -> int:
    if args.backend == "all" and args.voice:
        raise TTSError("--voice 与 --backend all 不能同时使用；请指定具体后端")
    backends = ["kokoro", "qwen3-tts"] if args.backend == "all" else [args.backend]
    if args.check and args.download:
        raise TTSError("--check 与 --download 不能同时使用")
    for backend in backends:
        voice = args.voice
        if backend == "qwen3-tts" and voice:
            voice = qwen3.resolve_voice(QWEN, voice)
        _run_fetch(backend, check=args.check, download=args.download,
                   voice=voice)
    return 0


def cmd_align(args) -> int:
    text = _text(args)
    audio = Path(args.audio).expanduser().resolve()
    words = align.align_audio(QWEN, audio, text, args.language)
    path = Path(args.out).expanduser().resolve() if args.out else audio.with_suffix(".words.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"words": words}, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    print(f"词边界：{path}（{len(words)} 个）")
    return 0


def _text_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--text")
    parser.add_argument("--text-file")
    parser.add_argument("--words-out")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tts", description="全局 TTS 技能")
    parser.add_argument("--data-root", help="数据和模型根目录；默认 TTS_HOME 或 ~/.tts")
    sub = parser.add_subparsers(dest="command", required=True)

    doctor = sub.add_parser("doctor", help="检查依赖、模型和音色")
    doctor.add_argument("--strict", action="store_true", help="核验运行依赖与模型，缺项时返回非零")
    doctor.add_argument("--backend", choices=("all", *DOCTOR_PACKAGES), default="all",
                        help="只诊断所选后端，默认检查全部")
    doctor.set_defaults(func=cmd_doctor)

    voices = sub.add_parser("voices", help="列出可用音色")
    voices.add_argument("--backend", choices=("all", "edge-tts", "kokoro", "qwen3-tts"),
                        default="all")
    voices.add_argument("--locale", default="zh-CN", help="edge-tts 区域；all 为全部")
    voices.add_argument("--json", action="store_true")
    voices.set_defaults(func=cmd_voices)

    say = sub.add_parser("say", help="文本转语音")
    say.add_argument("--backend", choices=("edge-tts", "kokoro", "qwen3-tts"), required=True)
    say.add_argument("--voice", required=True)
    say.add_argument("--rate", default="+0%")
    say.add_argument("--out")
    say.add_argument("--align", action="store_true", help="同时生成词边界")
    _text_options(say)
    say.set_defaults(func=cmd_say)

    clone = sub.add_parser("clone", help="从参考音频创建克隆音色并可选合成")
    clone.add_argument("--name", required=True)
    clone.add_argument("--ref-audio", required=True)
    clone.add_argument("--ref-text", required=True)
    clone.add_argument("--user-authorized", required=True,
                       help="用户明确要求复用该参考音色的原文")
    clone.add_argument("--language", default="Chinese")
    clone.add_argument("--gender", default="")
    clone.add_argument("--rate", default="+0%")
    clone.add_argument("--out")
    clone.add_argument("--align", action="store_true")
    clone.add_argument("--force", action="store_true")
    clone.add_argument("--source-platform")
    clone.add_argument("--source-url")
    clone.add_argument("--source-author")
    _text_options(clone)
    clone.set_defaults(func=cmd_clone)

    models = sub.add_parser("models", help="检查或恢复本地模型")
    models.add_argument("action", choices=("check", "fetch"))
    models.add_argument("--backend", choices=("all", "kokoro", "qwen3-tts"), default="all")
    models.add_argument("--voice")
    models.add_argument("--download", action="store_true")
    models.set_defaults(func=cmd_models)

    align_parser = sub.add_parser("align", help="对已有音频按原文做强制对齐")
    align_parser.add_argument("--audio", required=True)
    align_parser.add_argument("--language", default="zh")
    align_parser.add_argument("--out")
    _text_options(align_parser)
    align_parser.set_defaults(func=cmd_align)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    args = _parser().parse_args(argv)
    if args.data_root:
        global DATA_ROOT, MODELS, KOKORO, QWEN
        DATA_ROOT = Path(args.data_root).expanduser().resolve()
        MODELS = DATA_ROOT / "models"
        KOKORO = MODELS / "kokoro"
        QWEN = MODELS
    from .setup_data import ensure
    ensure(DATA_ROOT)
    if args.command == "models":
        args.check = args.action == "check"
    try:
        return args.func(args)
    except (TTSError, ValueError, OSError, ImportError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
