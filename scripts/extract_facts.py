#!/usr/bin/env python
import argparse
import sys
from pathlib import Path
import logging
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.pipeline import PipelineConfig, extract_facts_pipeline

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--views-dir", default="views")
    parser.add_argument("--period", default=None)
    args = parser.parse_args()
    cfg = PipelineConfig()
    out = extract_facts_pipeline(views_dir=args.views_dir, config=cfg, period=args.period)
    print(out)
