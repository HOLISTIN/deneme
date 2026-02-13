# Shorts Maker (Fully Free/Open-Source YouTube Shorts Pipeline)

A complete automated pipeline:

`Input sentence → Script generation → AI voiceover → Visual fetch/crop → Vertical short.mp4`

## Features

- **Script generation** (60-90 words) with hook-first structure
  - Free Hugging Face Inference API backend
  - Local Transformers backend option
- **Natural TTS voiceover** with **Piper TTS** (local, open-source)
- **Visual fetch** from free-tier APIs:
  - Pexels API (preferred)
  - Pixabay API
- **Auto 9:16 image crop** for YouTube Shorts
- **Video compilation** with audio + smooth fades + burnt-in subtitle block
- **SRT subtitle file** auto-generated
- Modular code architecture with environment configuration

## Project Structure

```text
src/shorts_maker/
  cli.py                # CLI entrypoint
  config.py             # .env and settings loader
  pipeline.py           # End-to-end orchestration
  script_generator.py   # LLM script generation + keyword extraction
  tts.py                # Piper voice generation + subtitle timing
  visuals.py            # Pexels/Pixabay fetch + 9:16 crop
  video.py              # MP4 compilation (H.264)
```

## Requirements

- Python 3.10+
- ffmpeg available on PATH
- ImageMagick installed (required by MoviePy TextClip for subtitles)

## Setup

1. Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

2. Configure environment:

```bash
cp .env.example .env
```

Set keys in `.env`:

- `HF_API_KEY` (for `TEXT_BACKEND=hf_api`)
- `PEXELS_API_KEY` or `PIXABAY_API_KEY` (depending on `VISUAL_BACKEND`)

> All services used are free-tier or open-source local.

## Run

```bash
shorts-maker "Octopuses have three hearts and blue blood"
```

Outputs are generated in:

```text
output/<topic-slug>/
  script.txt
  voiceover.wav
  captions.srt
  raw_images/*.jpg
  images/*.jpg
  short.mp4
```

## Notes on Free/Open-Source Compliance

- Text: Hugging Face API free tier or local Transformers models
- TTS: Piper TTS local model inference
- Visuals: Pexels/Pixabay free APIs
- Rendering: MoviePy + FFmpeg (open-source)

## Optional Enhancements

- Add a local background music track and mix in MoviePy
- Replace static subtitle block with word-level animated captions
- Add first-frame hook card before image sequence
