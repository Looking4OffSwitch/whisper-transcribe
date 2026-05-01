# Whisper Transcribe

Local Whisper transcription for macOS. This project transcribes either:

- one audio file, or
- every supported audio file in a folder, recursively by default.

For each audio file, the output text file contains:

```text
original-file-name.mp3
transcribed text

---
```

## Model Choice

The scripts default to `large-v3`, the best quality model available in the standard `openai-whisper` package. OpenAI also provides `turbo`, an optimized version of `large-v3` that is much faster with a small accuracy tradeoff.

## Requirements

- macOS
- Python 3.10 or newer
- `uv`
- `ffmpeg`
- OpenAI Whisper Python package, installed by `uv` from `pyproject.toml`

## Quick Setup

Open Terminal and run:

```bash
# 1. Install Homebrew if needed:
# https://brew.sh

# 2. Install uv and ffmpeg
brew install uv ffmpeg

# 3. Clone this repository
git clone https://github.com/Looking4OffSwitch/whisper-transcribe.git
cd whisper-transcribe

# 4. Install Python dependencies
uv sync
```

The first transcription will download the Whisper model weights. `large-v3` is large, so the first run can take a while and requires several GB of free disk space.

## Usage

The recommended entry point is `transcribe.sh`, which uses `uv` to run the Python script with the locked project dependencies.

### Transcribe a folder

```bash
./transcribe.sh ~/Desktop/"Abridge Script" -o ~/Desktop/abridge_transcripts.txt
```

### Transcribe a zip that you have already unzipped

```bash
unzip ~/Desktop/"Abridge Script.zip" -d ~/Desktop
./transcribe.sh ~/Desktop/"Abridge Script" -o ~/Desktop/abridge_transcripts.txt
```

### Transcribe a single MP3

```bash
./transcribe.sh ~/Desktop/audio.mp3 -o ~/Desktop/audio_transcript.txt
```

### Transcribe the included sample

```bash
./transcribe.sh sample_audio/sample.mp3 -o sample_transcript.txt
```

### Show script help

```bash
./transcribe.sh --help
```

### Use automatic language detection

The default assumes English audio. To let Whisper detect the language:

```bash
./transcribe.sh ~/Desktop/"Abridge Script" -o ~/Desktop/abridge_transcripts.txt --language auto
```

### Choose a faster Whisper model

```bash
./transcribe.sh ~/Desktop/"Abridge Script" -o ~/Desktop/abridge_transcripts.txt --model turbo
```

Available models include `tiny`, `base`, `small`, `medium`, `large-v3`, and `turbo`. Run `./transcribe.sh --help` for the full list.

### Do not recurse into subfolders

```bash
./transcribe.sh ~/Desktop/"Abridge Script" -o ~/Desktop/abridge_transcripts.txt --no-recursive
```

## Notes for Apple Silicon Macs

`large-v3` gives the best quality but can be slow. For a large number of MP3s, you may want to start with one file to estimate runtime:

```bash
./transcribe.sh ~/Desktop/test.mp3 -o ~/Desktop/test_transcript.txt
```

If runtime is too slow, use:

```bash
./transcribe.sh ~/Desktop/"Abridge Script" -o ~/Desktop/abridge_transcripts.txt --model turbo
```

## Troubleshooting

### `ffmpeg: command not found`

Install ffmpeg:

```bash
brew install ffmpeg
```

### `zsh: command not found: python`

Run the script through `uv`:

```bash
./transcribe.sh ~/Desktop/audio.mp3 -o ~/Desktop/audio_transcript.txt
```

### Out of disk space or very slow transcription

The `large-v3` model is large. Free up disk space or use the faster/smaller `turbo` model:

```bash
./transcribe.sh ~/Desktop/"Abridge Script" -o ~/Desktop/abridge_transcripts.txt --model turbo
```

## Python Entry Point

You can also run the Python script directly through `uv`:

```bash
uv run python transcribe_whisper.py sample_audio/sample.mp3 -o sample_transcript.txt
```
