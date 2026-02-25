#!/usr/bin/env python
import sys
from pathlib import Path
import logging
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.pipeline import PipelineConfig, run_eval_pipeline

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    cfg = PipelineConfig()
    out = run_eval_pipeline(config=cfg)
    print(out)
