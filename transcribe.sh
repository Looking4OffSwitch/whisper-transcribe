#!/usr/bin/env bash
set -euo pipefail

DEFAULT_MODEL="large-v3"
MODELS=(
  "tiny"
  "tiny.en"
  "base"
  "base.en"
  "small"
  "small.en"
  "medium"
  "medium.en"
  "large"
  "large-v1"
  "large-v2"
  "large-v3"
  "large-v3-turbo"
  "turbo"
)

usage() {
  cat <<EOF
Usage:
  ./transcribe.sh [options] <audio-file-or-folder>

Transcribe a single audio file or every supported audio file in a folder.

Options:
  -o, --output PATH      Output transcript file. Default: transcripts.txt
  -m, --model MODEL      Whisper model to use. Default: ${DEFAULT_MODEL}
                         Available: ${MODELS[*]}
  --language CODE        Spoken language code, e.g. en, es, fr. Use auto for
                         language detection. Default: en
  --task TASK            transcribe or translate. Default: transcribe
  --no-recursive         For folders, only process files directly inside the folder.
  --verbose              Print Whisper's detailed progress output.
  -h, --help             Show this help message.

Examples:
  ./transcribe.sh sample_audio/sample.mp3
  ./transcribe.sh -o sample_transcript.txt --model small sample_audio/sample.mp3
  ./transcribe.sh --model turbo ~/Desktop/"Abridge Script"
EOF
}

is_valid_model() {
  local candidate="$1"
  local model

  for model in "${MODELS[@]}"; do
    if [[ "$candidate" == "$model" ]]; then
      return 0
    fi
  done

  return 1
}

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
model="$DEFAULT_MODEL"
forwarded_args=()
input_path=""

while (($#)); do
  case "$1" in
    -h|--help)
      usage
      exit 0
      ;;
    -m|--model)
      if [[ $# -lt 2 ]]; then
        echo "Error: $1 requires a model name." >&2
        exit 1
      fi
      model="$2"
      shift 2
      ;;
    --model=*)
      model="${1#*=}"
      shift
      ;;
    -o|--output)
      if [[ $# -lt 2 ]]; then
        echo "Error: $1 requires an output path." >&2
        exit 1
      fi
      forwarded_args+=("$1" "$2")
      shift 2
      ;;
    --output=*)
      forwarded_args+=("$1")
      shift
      ;;
    --language|--task)
      if [[ $# -lt 2 ]]; then
        echo "Error: $1 requires a value." >&2
        exit 1
      fi
      forwarded_args+=("$1" "$2")
      shift 2
      ;;
    --language=*|--task=*)
      forwarded_args+=("$1")
      shift
      ;;
    --no-recursive|--verbose)
      forwarded_args+=("$1")
      shift
      ;;
    --)
      shift
      break
      ;;
    -*)
      echo "Error: unknown option: $1" >&2
      echo "Run ./transcribe.sh --help for usage." >&2
      exit 1
      ;;
    *)
      if [[ -n "$input_path" ]]; then
        echo "Error: only one audio file or folder can be provided." >&2
        exit 1
      fi
      input_path="$1"
      shift
      ;;
  esac
done

if (($#)); then
  if [[ -n "$input_path" || $# -gt 1 ]]; then
    echo "Error: only one audio file or folder can be provided." >&2
    exit 1
  fi
  input_path="$1"
fi

if [[ -z "$input_path" ]]; then
  usage
  exit 1
fi

if ! is_valid_model "$model"; then
  echo "Error: unsupported model: $model" >&2
  echo "Available models: ${MODELS[*]}" >&2
  exit 1
fi

exec uv run --project "$script_dir" python "$script_dir/transcribe_whisper.py" \
  "$input_path" --model "$model" "${forwarded_args[@]}"
