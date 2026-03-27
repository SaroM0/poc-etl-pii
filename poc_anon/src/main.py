from __future__ import annotations

import argparse
import json
from pathlib import Path

from poc_anon.src.pipeline import PiiPipeline
from poc_anon.src.utils.file_utils import ensure_directories
from poc_anon.src.utils.logger import setup_logger


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the focused PII anonymization PoC.")
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path.cwd() / "poc_anon",
        help="Base directory for input, output, logs and config.",
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=None,
        help="Optional input directory override.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    base_dir = args.base_dir.resolve()
    ensure_directories(base_dir)
    logger = setup_logger(base_dir / "logs" / "run.log")

    pipeline = PiiPipeline(base_dir=base_dir, logger=logger)
    summary = pipeline.run(input_dir=args.input_dir or base_dir / "input_docs")

    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
