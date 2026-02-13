from __future__ import annotations

import argparse
import json

from .config import Settings
from .pipeline import ShortsPipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Automated YouTube Shorts Generator")
    parser.add_argument("topic", type=str, help="Single sentence topic input")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    settings = Settings.from_env()
    pipeline = ShortsPipeline(settings)
    outputs = pipeline.run(args.topic)

    serializable = {k: str(v) for k, v in outputs.items()}
    print(json.dumps(serializable, indent=2))


if __name__ == "__main__":
    main()
