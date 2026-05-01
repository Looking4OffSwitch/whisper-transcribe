#!/usr/bin/env python3
"""
Transcribe one audio file or every audio file in a folder using OpenAI Whisper.

Output format for each file:

filename.mp3
transcribed text

---
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Iterable

import whisper
from tqdm import tqdm

AUDIO_EXTENSIONS = {
    ".mp3",
    ".m4a",
    ".wav",
    ".aac",
    ".flac",
    ".ogg",
    ".opus",
    ".wma",
    ".mp4",
    ".mov",
}


def find_audio_files(input_path: Path, recursive: bool) -> list[Path]:
    if input_path.is_file():
        if input_path.suffix.lower() not in AUDIO_EXTENSIONS:
            raise ValueError(f"Input file does not look like an audio/video file: {input_path}")
        return [input_path]

    if not input_path.is_dir():
        raise FileNotFoundError(f"Input path does not exist: {input_path}")

    iterator: Iterable[Path] = input_path.rglob("*") if recursive else input_path.glob("*")
    files = [p for p in iterator if p.is_file() and p.suffix.lower() in AUDIO_EXTENSIONS]
    return sorted(files, key=lambda p: str(p.relative_to(input_path)).lower())


def transcribe_files(
    files: list[Path],
    output_path: Path,
    model_name: str,
    language: str | None,
    task: str,
    verbose: bool,
) -> None:
    if not files:
        raise ValueError("No supported audio files were found.")

    print(f"Loading Whisper model: {model_name}", file=sys.stderr)
    model = whisper.load_model(model_name)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as out:
        with tqdm(
            files,
            desc="Transcribing files",
            disable=len(files) == 1,
            file=sys.stderr,
            unit="file",
        ) as progress:
            for index, audio_path in enumerate(progress, start=1):
                if len(files) == 1:
                    print(f"[{index}/{len(files)}] Transcribing: {audio_path.name}", file=sys.stderr)
                else:
                    progress.set_postfix_str(audio_path.name, refresh=True)

                result = model.transcribe(
                    str(audio_path),
                    language=language,
                    task=task,
                    verbose=verbose,
                    fp16=False,  # safest on CPU/macOS; Whisper will still work on Apple Silicon
                )

                text = (result.get("text") or "").strip()

                out.write(audio_path.name)
                out.write("\n")
                out.write(text)
                out.write("\n\n---\n\n")
                out.flush()

    print(f"Done. Wrote transcript file: {output_path}", file=sys.stderr)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Transcribe one audio file or a folder of audio files with OpenAI Whisper."
    )
    parser.add_argument(
        "input",
        type=Path,
        help="Path to a single audio file or a folder containing audio files.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("transcripts.txt"),
        help="Output text file. Default: transcripts.txt",
    )
    parser.add_argument(
        "-m",
        "--model",
        default="large-v3",
        help=(
            "Whisper model to use. Default: large-v3 for highest quality. "
            "Use turbo when speed matters more than maximum accuracy."
        ),
    )
    parser.add_argument(
        "--language",
        default="en",
        help=(
            "Spoken language code, e.g. en, es, fr. Default: en. "
            "Use 'auto' to let Whisper detect the language."
        ),
    )
    parser.add_argument(
        "--task",
        choices=["transcribe", "translate"],
        default="transcribe",
        help="Use 'transcribe' to keep the original language, or 'translate' to translate to English.",
    )
    parser.add_argument(
        "--no-recursive",
        action="store_true",
        help="For folders, only process files directly inside the folder, not subfolders.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print Whisper's detailed progress output.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    language = None if args.language.lower() == "auto" else args.language

    try:
        files = find_audio_files(args.input.expanduser(), recursive=not args.no_recursive)
        transcribe_files(
            files=files,
            output_path=args.output.expanduser(),
            model_name=args.model,
            language=language,
            task=args.task,
            verbose=args.verbose,
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
