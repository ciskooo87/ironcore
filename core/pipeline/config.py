from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


@dataclass
class PipelineConfig:
    data_dir: Path = Path(os.getenv("IRONCORE_DATA_DIR", "data"))
    views_dir: Path = Path(os.getenv("IRONCORE_VIEWS_DIR", "views"))
    artifacts_dir: Path = Path(os.getenv("IRONCORE_ARTIFACTS_DIR", "artifacts"))
    facts_file: Path = Path(os.getenv("IRONCORE_FACTS_FILE", "facts.jsonl"))
    summary_views_file: Path = Path(os.getenv("IRONCORE_SUMMARY_FILE", "summary_views.json"))
    analysis_file: Path = Path(os.getenv("IRONCORE_ANALYSIS_FILE", "analysis.json"))
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
    default_entity: str = os.getenv("IRONCORE_ENTITY_DEFAULT", "IRONCORE_DEFAULT")

    def ensure_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.views_dir.mkdir(parents=True, exist_ok=True)
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)
