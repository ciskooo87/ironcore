#!/usr/bin/env python
import argparse
import sys
from pathlib import Path
import logging
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.pipeline import PipelineConfig, build_views_pipeline, extract_facts_pipeline, ask_llm_pipeline

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--q", required=True)
    parser.add_argument("--period", default=None)
    parser.add_argument("--file", default=None)
    args = parser.parse_args()
    cfg = PipelineConfig()
    if args.file:
        build_views_pipeline(args.file, config=cfg)
        extract_facts_pipeline(views_dir=str(cfg.views_dir), config=cfg)
    out = ask_llm_pipeline(question=args.q, period=args.period, config=cfg)
    print(out)
