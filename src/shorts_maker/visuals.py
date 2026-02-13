from __future__ import annotations

from pathlib import Path
from urllib.parse import quote_plus

import requests
from PIL import Image


class VisualFetcher:
    def __init__(self, backend: str, pexels_api_key: str, pixabay_api_key: str):
        self.backend = backend
        self.pexels_api_key = pexels_api_key
        self.pixabay_api_key = pixabay_api_key

    def fetch(self, keywords: list[str], count: int, out_dir: Path) -> list[Path]:
        out_dir.mkdir(parents=True, exist_ok=True)
        query = " ".join(keywords[:4]) or "technology"
        if self.backend == "pexels":
            urls = self._search_pexels(query, count)
        elif self.backend == "pixabay":
            urls = self._search_pixabay(query, count)
        else:
            raise ValueError(f"Unsupported visual backend: {self.backend}")

        paths = []
        for i, url in enumerate(urls):
            img_path = out_dir / f"image_{i+1:02}.jpg"
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            img_path.write_bytes(resp.content)
            paths.append(img_path)
        return paths

    def _search_pexels(self, query: str, count: int) -> list[str]:
        if not self.pexels_api_key:
            raise ValueError("PEXELS_API_KEY is required for pexels backend")
        response = requests.get(
            "https://api.pexels.com/v1/search",
            headers={"Authorization": self.pexels_api_key},
            params={"query": query, "per_page": max(count, 10), "orientation": "portrait"},
            timeout=60,
        )
        response.raise_for_status()
        payload = response.json()
        return [p["src"]["large2x"] for p in payload.get("photos", [])[:count]]

    def _search_pixabay(self, query: str, count: int) -> list[str]:
        if not self.pixabay_api_key:
            raise ValueError("PIXABAY_API_KEY is required for pixabay backend")
        url = (
            "https://pixabay.com/api/?key="
            f"{self.pixabay_api_key}&q={quote_plus(query)}&image_type=photo&orientation=vertical&per_page={max(count, 10)}"
        )
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        payload = response.json()
        return [h["largeImageURL"] for h in payload.get("hits", [])[:count]]


def crop_to_vertical_916(image_path: Path, out_path: Path, resolution: tuple[int, int]) -> Path:
    target_w, target_h = resolution
    target_ratio = target_w / target_h

    img = Image.open(image_path).convert("RGB")
    width, height = img.size
    src_ratio = width / height

    if src_ratio > target_ratio:
        new_w = int(height * target_ratio)
        left = (width - new_w) // 2
        box = (left, 0, left + new_w, height)
    else:
        new_h = int(width / target_ratio)
        top = (height - new_h) // 2
        box = (0, top, width, top + new_h)

    cropped = img.crop(box).resize((target_w, target_h), Image.Resampling.LANCZOS)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cropped.save(out_path, quality=95)
    return out_path
