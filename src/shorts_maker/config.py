from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass
class Settings:
    text_backend: str = "hf_api"
    hf_api_key: str = ""
    hf_text_model: str = "mistralai/Mistral-7B-Instruct-v0.2"
    local_text_model: str = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

    visual_backend: str = "pexels"
    pexels_api_key: str = ""
    pixabay_api_key: str = ""

    piper_model_name: str = "en_US-lessac-medium"
    piper_model_dir: Path = Path(".cache/piper")

    output_dir: Path = Path("output")
    fps: int = 30
    video_resolution: tuple[int, int] = (1080, 1920)

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        resolution = os.getenv("VIDEO_RESOLUTION", "1080x1920")
        width, height = resolution.split("x")
        return cls(
            text_backend=os.getenv("TEXT_BACKEND", "hf_api"),
            hf_api_key=os.getenv("HF_API_KEY", ""),
            hf_text_model=os.getenv("HF_TEXT_MODEL", "mistralai/Mistral-7B-Instruct-v0.2"),
            local_text_model=os.getenv("LOCAL_TEXT_MODEL", "TinyLlama/TinyLlama-1.1B-Chat-v1.0"),
            visual_backend=os.getenv("VISUAL_BACKEND", "pexels"),
            pexels_api_key=os.getenv("PEXELS_API_KEY", ""),
            pixabay_api_key=os.getenv("PIXABAY_API_KEY", ""),
            piper_model_name=os.getenv("PIPER_MODEL_NAME", "en_US-lessac-medium"),
            piper_model_dir=Path(os.getenv("PIPER_MODEL_DIR", ".cache/piper")),
            output_dir=Path(os.getenv("OUTPUT_DIR", "output")),
            fps=int(os.getenv("FPS", "30")),
            video_resolution=(int(width), int(height)),
        )
