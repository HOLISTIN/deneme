from __future__ import annotations

import re
import textwrap

import requests


PROMPT_TEMPLATE = textwrap.dedent(
    """
    You are a viral science + education short-form script writer.
    Expand the user topic into a 60-90 word YouTube Shorts script.

    Constraints:
    - First line must be a strong hook for first 3 seconds.
    - Keep it crisp, specific, and punchy.
    - No fluff, no hashtags.
    - Include one surprising detail.
    - End with a light engagement trigger sentence.

    Topic: {topic}
    Output only the final script.
    """
).strip()


class ScriptGenerator:
    def __init__(self, backend: str, hf_api_key: str, hf_text_model: str, local_text_model: str):
        self.backend = backend
        self.hf_api_key = hf_api_key
        self.hf_text_model = hf_text_model
        self.local_text_model = local_text_model

    def generate(self, topic_sentence: str) -> str:
        if self.backend == "hf_api":
            script = self._generate_hf_api(topic_sentence)
        elif self.backend == "local_transformers":
            script = self._generate_local_transformers(topic_sentence)
        else:
            raise ValueError(f"Unsupported text backend: {self.backend}")
        return self._post_clean(script)

    def _generate_hf_api(self, topic_sentence: str) -> str:
        if not self.hf_api_key:
            raise ValueError("HF_API_KEY is required for hf_api backend")
        prompt = PROMPT_TEMPLATE.format(topic=topic_sentence)
        response = requests.post(
            f"https://api-inference.huggingface.co/models/{self.hf_text_model}",
            headers={"Authorization": f"Bearer {self.hf_api_key}"},
            json={
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 180,
                    "temperature": 0.8,
                    "top_p": 0.9,
                    "return_full_text": False,
                },
                "options": {"wait_for_model": True},
            },
            timeout=120,
        )
        response.raise_for_status()
        payload = response.json()
        if isinstance(payload, list) and payload:
            return payload[0].get("generated_text", "")
        if isinstance(payload, dict) and "generated_text" in payload:
            return payload["generated_text"]
        raise RuntimeError(f"Unexpected HF response: {payload}")

    def _generate_local_transformers(self, topic_sentence: str) -> str:
        from transformers import pipeline

        prompt = PROMPT_TEMPLATE.format(topic=topic_sentence)
        generator = pipeline("text-generation", model=self.local_text_model)
        out = generator(prompt, max_new_tokens=180, do_sample=True, temperature=0.8, top_p=0.9)
        return out[0]["generated_text"].replace(prompt, "").strip()

    @staticmethod
    def _post_clean(script: str) -> str:
        script = re.sub(r"\s+", " ", script).strip()
        words = script.split()
        if len(words) > 95:
            script = " ".join(words[:95])
        return script


def extract_keywords(script: str, n: int = 8) -> list[str]:
    stop_words = {
        "the", "a", "an", "and", "or", "to", "of", "in", "on", "is", "are", "for", "with",
        "this", "that", "it", "as", "by", "from", "at", "be", "you", "your", "we", "was", "were",
    }
    tokens = re.findall(r"[A-Za-z]{4,}", script.lower())
    deduped = []
    for token in tokens:
        if token in stop_words or token in deduped:
            continue
        deduped.append(token)
    return deduped[:n]
