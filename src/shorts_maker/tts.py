from __future__ import annotations

import json
import subprocess
from pathlib import Path

import requests


class PiperTTS:
    def __init__(self, model_name: str, model_dir: Path):
        self.model_name = model_name
        self.model_dir = model_dir
        self.model_dir.mkdir(parents=True, exist_ok=True)

    @property
    def model_path(self) -> Path:
        return self.model_dir / f"{self.model_name}.onnx"

    @property
    def config_path(self) -> Path:
        return self.model_dir / f"{self.model_name}.onnx.json"

    def ensure_model(self) -> None:
        if self.model_path.exists() and self.config_path.exists():
            return
        base = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/{self.model_name.split('-')[-1]}/{self.model_name}"
        self._download_file(f"{base}.onnx", self.model_path)
        self._download_file(f"{base}.onnx.json", self.config_path)

    @staticmethod
    def _download_file(url: str, dest: Path) -> None:
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        dest.write_bytes(r.content)

    def synthesize(self, text: str, out_wav: Path) -> Path:
        self.ensure_model()
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "piper",
            "--model",
            str(self.model_path),
            "--config",
            str(self.config_path),
            "--output_file",
            str(out_wav),
        ]
        subprocess.run(cmd, input=text.encode("utf-8"), check=True)
        return out_wav


def estimate_duration_from_wav(wav_path: Path) -> float:
    import wave

    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
    return frames / float(rate)


def build_word_level_timing(script: str, total_duration: float) -> list[tuple[str, float, float]]:
    words = script.split()
    if not words:
        return []
    step = total_duration / len(words)
    timeline = []
    for i, w in enumerate(words):
        timeline.append((w, i * step, (i + 1) * step))
    return timeline


def write_srt(script: str, total_duration: float, out_path: Path, chunk_size: int = 5) -> Path:
    timings = build_word_level_timing(script, total_duration)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    def fmt(sec: float) -> str:
        ms = int((sec - int(sec)) * 1000)
        s = int(sec) % 60
        m = (int(sec) // 60) % 60
        h = int(sec) // 3600
        return f"{h:02}:{m:02}:{s:02},{ms:03}"

    lines = []
    idx = 1
    for i in range(0, len(timings), chunk_size):
        block = timings[i:i + chunk_size]
        text = " ".join(w for w, _, _ in block)
        start = block[0][1]
        end = block[-1][2]
        lines.append(f"{idx}\n{fmt(start)} --> {fmt(end)}\n{text}\n")
        idx += 1

    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path
