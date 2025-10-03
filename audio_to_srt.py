#!/usr/bin/env python3
"""
Audio to SRT Converter with Custom Word Patterns
Converts audio files to .srt subtitles with configurable word-per-subtitle patterns
"""

import whisper
import argparse
import sys
from pathlib import Path
import pysrt
from datetime import timedelta


class SubtitleGenerator:
    def __init__(self, word_pattern):
        """
        Initialize subtitle generator with word pattern
        Args:
            word_pattern: List of integers representing words per subtitle (e.g., [1, 2, 1])
        """
        self.word_pattern = word_pattern
        self.pattern_length = len(word_pattern)

    def transcribe_audio(self, audio_path, model_size="base"):
        """
        Transcribe audio file using Whisper
        Args:
            audio_path: Path to audio file
            model_size: Whisper model size (tiny, base, small, medium, large)
        Returns:
            Transcription result with word-level timestamps
        """
        print(f"Loading Whisper model: {model_size}...")
        model = whisper.load_model(model_size)

        print(f"Transcribing audio: {audio_path}...")
        result = model.transcribe(str(audio_path), word_timestamps=True)

        return result

    def extract_words_with_timestamps(self, transcription_result):
        """
        Extract individual words with timestamps from transcription
        Args:
            transcription_result: Result from Whisper transcription
        Returns:
            List of tuples (word, start_time, end_time)
        """
        words = []
        for segment in transcription_result['segments']:
            if 'words' in segment:
                for word_info in segment['words']:
                    words.append({
                        'word': word_info['word'].strip(),
                        'start': word_info['start'],
                        'end': word_info['end']
                    })
        return words

    def create_subtitles(self, words):
        """
        Create subtitles following the word pattern
        Args:
            words: List of word dictionaries with timestamps
        Returns:
            pysrt.SubRipFile object
        """
        subs = pysrt.SubRipFile()
        word_index = 0
        pattern_index = 0
        subtitle_index = 1

        while word_index < len(words):
            # Get number of words for this subtitle from pattern
            words_in_subtitle = self.word_pattern[pattern_index % self.pattern_length]

            # Collect words for this subtitle
            subtitle_words = []
            start_time = None
            end_time = None

            for i in range(words_in_subtitle):
                if word_index >= len(words):
                    break

                word_data = words[word_index]
                subtitle_words.append(word_data['word'])

                if start_time is None:
                    start_time = word_data['start']
                end_time = word_data['end']

                word_index += 1

            # Create subtitle entry if we have words
            if subtitle_words:
                sub = pysrt.SubRipItem(
                    index=subtitle_index,
                    start=self._seconds_to_time(start_time),
                    end=self._seconds_to_time(end_time),
                    text=' '.join(subtitle_words)
                )
                subs.append(sub)
                subtitle_index += 1

            pattern_index += 1

        return subs

    def _seconds_to_time(self, seconds):
        """Convert seconds (float) to SubRipTime"""
        td = timedelta(seconds=seconds)
        hours = td.seconds // 3600
        minutes = (td.seconds % 3600) // 60
        secs = td.seconds % 60
        millis = td.microseconds // 1000
        return pysrt.SubRipTime(hours=hours, minutes=minutes, seconds=secs, milliseconds=millis)

    def process_audio_to_srt(self, audio_path, output_path, model_size="base"):
        """
        Complete pipeline: audio -> transcription -> SRT file
        Args:
            audio_path: Path to input audio file
            output_path: Path to output .srt file
            model_size: Whisper model size
        """
        # Transcribe
        result = self.transcribe_audio(audio_path, model_size)

        # Extract words
        print("Extracting words with timestamps...")
        words = self.extract_words_with_timestamps(result)
        print(f"Total words extracted: {len(words)}")

        # Create subtitles
        print(f"Creating subtitles with pattern: {self.word_pattern}")
        subs = self.create_subtitles(words)

        # Save to file
        print(f"Saving subtitles to: {output_path}")
        subs.save(output_path, encoding='utf-8')
        print(f"✓ Successfully created {len(subs)} subtitles")


def parse_pattern(pattern_str):
    """
    Parse pattern string like '1,2,1' into list [1, 2, 1]
    """
    try:
        pattern = [int(x.strip()) for x in pattern_str.split(',')]
        if not pattern or any(x < 1 for x in pattern):
            raise ValueError("Pattern must contain positive integers")
        return pattern
    except ValueError as e:
        raise argparse.ArgumentTypeError(f"Invalid pattern format: {e}")


def main():
    parser = argparse.ArgumentParser(
        description='Convert audio to SRT subtitles with custom word patterns',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # 1 word per subtitle
  python audio_to_srt.py input.mp3 -p 1

  # Pattern: 1, 2, 1 words repeating
  python audio_to_srt.py input.mp3 -p 1,2,1

  # Use larger model for better accuracy
  python audio_to_srt.py input.mp3 -p 1,2,3 -m medium
        """
    )

    parser.add_argument('audio_file', type=str, help='Path to input audio file')
    parser.add_argument('-p', '--pattern', type=str, default='1,1,1',
                        help='Word pattern (e.g., "1,2,1" for 1 word, 2 words, 1 word repeating)')
    parser.add_argument('-o', '--output', type=str, default=None,
                        help='Output SRT file path (default: same as input with .srt extension)')
    parser.add_argument('-m', '--model', type=str, default='base',
                        choices=['tiny', 'base', 'small', 'medium', 'large'],
                        help='Whisper model size (default: base)')

    args = parser.parse_args()

    # Validate input file
    audio_path = Path(args.audio_file)
    if not audio_path.exists():
        print(f"Error: Audio file not found: {audio_path}", file=sys.stderr)
        sys.exit(1)

    # Parse pattern
    pattern = parse_pattern(args.pattern)

    # Determine output path
    output_path = args.output if args.output else audio_path.with_suffix('.srt')

    # Process
    generator = SubtitleGenerator(word_pattern=pattern)
    generator.process_audio_to_srt(audio_path, output_path, model_size=args.model)


if __name__ == '__main__':
    main()
