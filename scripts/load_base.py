#!/usr/bin/env python
import argparse
import sys
from pathlib import Path
import logging
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.pipeline import PipelineConfig, load_base_file

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    args = parser.parse_args()
    cfg = PipelineConfig()
    load_base_file(args.file, config=cfg)
    print("base_profile generated at artifacts/base_profile.json")
