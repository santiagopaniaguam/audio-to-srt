# Audio to SRT Converter

Convert audio files to SRT subtitles with customizable word-per-subtitle patterns.

## Features

- **Audio-to-Text Transcription**: Uses OpenAI's Whisper model
- **Custom Word Patterns**: Set how many words appear in each subtitle box
- **Repeating Patterns**: Define patterns like 1,2,1 that repeat throughout the subtitles
- **Multiple Model Sizes**: Choose accuracy vs speed with different Whisper models

## Requirements

- Python 3.7+
- FFmpeg (must be installed on your system)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Web Interface (Recommended)

Launch the web interface for easy file upload and configuration:

```bash
python app.py
```

Then open your browser to `http://localhost:5000`

The web interface provides:
- Drag-and-drop file upload
- Visual pattern configuration with examples
- Model selection dropdown
- Instant download of generated .srt files

### Command-Line Interface

For automation or scripting, use the CLI:

```bash
# 1 word per subtitle (pattern: 1,1,1...)
python audio_to_srt.py input.mp3 -p 1

# Alternating pattern: 1 word, 2 words, 1 word, repeat
python audio_to_srt.py input.mp3 -p 1,2,1

# 3 words per subtitle
python audio_to_srt.py input.mp3 -p 3

# Complex pattern with custom output file
python audio_to_srt.py input.mp3 -p 2,3,2,1 -o output.srt

# Use better model for higher accuracy
python audio_to_srt.py input.mp3 -p 1,2,1 -m medium
```

### Command-Line Options

```
positional arguments:
  audio_file            Path to input audio file

optional arguments:
  -h, --help            Show help message
  -p PATTERN, --pattern PATTERN
                        Word pattern (e.g., "1,2,1" for 1 word, 2 words, 1 word repeating)
                        Default: 1,1,1
  -o OUTPUT, --output OUTPUT
                        Output SRT file path (default: same as input with .srt extension)
  -m MODEL, --model MODEL
                        Whisper model size: tiny, base, small, medium, large
                        Default: base
```

## How It Works

1. **Transcription**: Audio is transcribed using Whisper with word-level timestamps
2. **Pattern Application**: Words are grouped into subtitles following your pattern
3. **SRT Generation**: Creates a properly formatted .srt file with timing

## Pattern Examples

- `1,1,1`: Every subtitle has 1 word
- `1,2,1`: First subtitle: 1 word, second: 2 words, third: 1 word, then repeats
- `3`: Every subtitle has 3 words
- `1,2,3,2,1`: Creates a pattern of 1→2→3→2→1 words, then repeats

## Model Sizes

| Model  | Speed | Accuracy | VRAM   |
|--------|-------|----------|--------|
| tiny   | Fast  | Basic    | ~1 GB  |
| base   | Fast  | Good     | ~1 GB  |
| small  | Medium| Better   | ~2 GB  |
| medium | Slow  | Great    | ~5 GB  |
| large  | Slowest| Best    | ~10 GB |

## Supported Audio Formats

MP3, MP4, WAV, M4A, FLAC, and other formats supported by ffmpeg.
