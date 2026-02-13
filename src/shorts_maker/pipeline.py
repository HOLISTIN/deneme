from __future__ import annotations

from pathlib import Path

from .config import Settings
from .script_generator import ScriptGenerator, extract_keywords
from .tts import PiperTTS, estimate_duration_from_wav, write_srt
from .video import build_vertical_video
from .visuals import VisualFetcher, crop_to_vertical_916


class ShortsPipeline:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.script_generator = ScriptGenerator(
            backend=settings.text_backend,
            hf_api_key=settings.hf_api_key,
            hf_text_model=settings.hf_text_model,
            local_text_model=settings.local_text_model,
        )
        self.tts = PiperTTS(settings.piper_model_name, settings.piper_model_dir)
        self.visual_fetcher = VisualFetcher(
            backend=settings.visual_backend,
            pexels_api_key=settings.pexels_api_key,
            pixabay_api_key=settings.pixabay_api_key,
        )

    def run(self, topic: str) -> dict[str, Path | str]:
        run_dir = self.settings.output_dir / self._slugify(topic)
        run_dir.mkdir(parents=True, exist_ok=True)

        script = self.script_generator.generate(topic)
        (run_dir / "script.txt").write_text(script, encoding="utf-8")

        narration_path = self.tts.synthesize(script, run_dir / "voiceover.wav")
        duration = estimate_duration_from_wav(narration_path)

        keywords = extract_keywords(script)
        raw_images = self.visual_fetcher.fetch(keywords, count=6, out_dir=run_dir / "raw_images")

        processed_images = []
        for i, img in enumerate(raw_images):
            processed_images.append(
                crop_to_vertical_916(
                    image_path=img,
                    out_path=run_dir / "images" / f"frame_{i+1:02}.jpg",
                    resolution=self.settings.video_resolution,
                )
            )

        srt_path = write_srt(script, duration, run_dir / "captions.srt")

        video_path = build_vertical_video(
            image_paths=processed_images,
            narration_wav=narration_path,
            output_mp4=run_dir / "short.mp4",
            script=script,
            resolution=self.settings.video_resolution,
            fps=self.settings.fps,
        )

        return {
            "script": script,
            "script_path": run_dir / "script.txt",
            "voiceover": narration_path,
            "captions": srt_path,
            "video": video_path,
        }

    @staticmethod
    def _slugify(text: str) -> str:
        chars = [c.lower() if c.isalnum() else "-" for c in text.strip()]
        slug = "".join(chars)
        while "--" in slug:
            slug = slug.replace("--", "-")
        return slug.strip("-")[:60] or "short"
