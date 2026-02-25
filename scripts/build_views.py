#!/usr/bin/env python
import argparse
import sys
from pathlib import Path
import logging
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.pipeline import PipelineConfig, build_views_pipeline

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    args = parser.parse_args()
    cfg = PipelineConfig()
    out = build_views_pipeline(args.file, config=cfg)
    print(out)
