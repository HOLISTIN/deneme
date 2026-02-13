from __future__ import annotations

from pathlib import Path

from moviepy.editor import AudioFileClip, CompositeVideoClip, ImageClip, TextClip, concatenate_videoclips


def build_vertical_video(
    image_paths: list[Path],
    narration_wav: Path,
    output_mp4: Path,
    script: str,
    resolution: tuple[int, int],
    fps: int,
) -> Path:
    output_mp4.parent.mkdir(parents=True, exist_ok=True)

    audio = AudioFileClip(str(narration_wav))
    total_duration = audio.duration
    per_image = max(total_duration / max(len(image_paths), 1), 1.5)

    clips = []
    for image in image_paths:
        clip = (
            ImageClip(str(image))
            .set_duration(per_image)
            .resize(newsize=resolution)
            .fadein(0.25)
            .fadeout(0.25)
        )
        clips.append(clip)

    video = concatenate_videoclips(clips, method="compose")
    if video.duration > total_duration:
        video = video.subclip(0, total_duration)
    else:
        video = video.set_duration(total_duration)

    subtitle = TextClip(
        script,
        fontsize=50,
        color="white",
        method="caption",
        size=(int(resolution[0] * 0.9), None),
        align="center",
        font="DejaVu-Sans-Bold",
        stroke_color="black",
        stroke_width=2,
    ).set_position(("center", int(resolution[1] * 0.75))).set_duration(total_duration)

    final = CompositeVideoClip([video, subtitle], size=resolution).set_audio(audio)
    final.write_videofile(
        str(output_mp4),
        codec="libx264",
        audio_codec="aac",
        fps=fps,
        preset="medium",
        threads=4,
    )
    return output_mp4
