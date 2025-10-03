#!/usr/bin/env python3
"""
Web interface for Audio to SRT Converter
"""

from flask import Flask, render_template, request, send_file, jsonify
from werkzeug.utils import secure_filename
import os
from pathlib import Path
import uuid
from audio_to_srt import SubtitleGenerator, parse_pattern

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Create folders if they don't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'mp3', 'wav', 'mp4', 'm4a', 'flac', 'ogg', 'webm'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/process', methods=['POST'])
def process_audio():
    try:
        # Check if file was uploaded
        if 'audio_file' not in request.files:
            return jsonify({'error': 'No audio file uploaded'}), 400

        file = request.files['audio_file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': f'Invalid file type. Allowed: {", ".join(ALLOWED_EXTENSIONS)}'}), 400

        # Get parameters
        pattern_str = request.form.get('pattern', '1,1,1')
        model_size = request.form.get('model', 'base')

        # Validate pattern
        try:
            pattern = parse_pattern(pattern_str)
        except Exception as e:
            return jsonify({'error': f'Invalid pattern: {str(e)}'}), 400

        # Save uploaded file with unique name
        unique_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        file_ext = filename.rsplit('.', 1)[1].lower()
        input_path = Path(app.config['UPLOAD_FOLDER']) / f"{unique_id}.{file_ext}"
        file.save(input_path)

        # Process audio
        output_path = Path(app.config['OUTPUT_FOLDER']) / f"{unique_id}.srt"

        generator = SubtitleGenerator(word_pattern=pattern)
        generator.process_audio_to_srt(input_path, output_path, model_size=model_size)

        # Clean up input file
        input_path.unlink()

        return jsonify({
            'success': True,
            'download_id': unique_id,
            'message': 'Processing complete!'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/download/<download_id>')
def download_file(download_id):
    try:
        # Sanitize download_id to prevent path traversal
        safe_id = secure_filename(download_id)
        output_path = Path(app.config['OUTPUT_FOLDER']) / f"{safe_id}.srt"

        if not output_path.exists():
            return "File not found", 404

        return send_file(
            output_path,
            as_attachment=True,
            download_name='subtitles.srt',
            mimetype='text/plain'
        )

    except Exception as e:
        return f"Error: {str(e)}", 500


if __name__ == '__main__':
    print("\n\033[36m" + "="*60 + "\033[0m")
    print("\033[1;32m Audio to SRT Converter\033[0m \033[90m|\033[0m \033[33mWeb Interface\033[0m")
    print("\033[36m" + "="*60 + "\033[0m")
    print("\n\033[35m>\033[0m Server: \033[4;34mhttp://localhost:5000\033[0m")
    print("\033[35m>\033[0m Status: \033[32mReady\033[0m\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
