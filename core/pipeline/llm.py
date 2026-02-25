from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import requests
import yaml

from .config import PipelineConfig
from .schemas import AnalysisModel

logger = logging.getLogger(__name__)


def _load_facts(facts_file: Path, period: str, question: str, limit: int = 120) -> list[dict[str, Any]]:
    keywords = [k.lower() for k in question.replace("?", "").split() if len(k) > 2]
    selected = []
    for line in facts_file.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("period") != period:
            continue
        blob = f"{row.get('view','')} {row.get('metric','')} {' '.join(row.get('tags',[]))}".lower()
        if any(k in blob for k in keywords):
            selected.append(row)
    if not selected:
        all_p = [json.loads(l) for l in facts_file.read_text(encoding="utf-8").splitlines() if json.loads(l).get("period") == period]
        selected = sorted(all_p, key=lambda x: abs(x.get("delta_mom") or 0), reverse=True)[:limit]
    return selected[:limit]


def _prompt(question: str, period: str, facts: list[dict[str, Any]]) -> str:
    return (
        "Você é um analista executivo. Compliance obrigatório:\n"
        "- Nunca recalcular números.\n"
        "- Nunca inventar causas sem evidência.\n"
        "- Separar claramente Fact vs Inference vs Hypothesis.\n"
        "- key_risks deve conter objetos com confidence 0-1 e evidence_refs.\n- root_causes e recommended_actions podem ser texto; se objeto, exigir confidence/evidence_refs.\n- executive_summary, questions_to_management e limitations devem ser listas de strings.\n"
        "- Saída JSON válida no schema solicitado.\n"
        f"Pergunta: {question}\n"
        f"Período: {period}\n"
        f"Facts (JSON): {json.dumps(facts, ensure_ascii=False)}\n"
        "Retorne apenas JSON."
    )


def _call_ollama(prompt: str, config: PipelineConfig) -> str:
    url = f"{config.ollama_base_url.rstrip('/')}/api/generate"
    resp = requests.post(url, json={"model": config.ollama_model, "prompt": prompt, "stream": False}, timeout=120)
    resp.raise_for_status()
    return resp.json().get("response", "{}")


def ask_llm_pipeline(question: str, period: str | None = None, config: PipelineConfig | None = None) -> dict:
    config = config or PipelineConfig()
    if not config.facts_file.exists():
        raise FileNotFoundError("facts.jsonl not found. Run extract_facts first")

    if not period:
        periods = sorted({json.loads(x).get("period") for x in config.facts_file.read_text(encoding="utf-8").splitlines()})
        period = periods[-1]

    facts = _load_facts(config.facts_file, period=period, question=question)
    prompt = _prompt(question, period, facts)
    raw = _call_ollama(prompt, config)

    repaired = False
    try:
        parsed = AnalysisModel.model_validate_json(raw)
    except Exception:
        logger.warning("LLM_JSON_REPAIR invalid output, retrying repair")
        repaired = True
        repair_prompt = (
            "Converta a saída abaixo em JSON válido no schema sem texto extra.\n"
            f"Saída inválida:\n{raw}"
        )
        raw = _call_ollama(repair_prompt, config)
        parsed = AnalysisModel.model_validate_json(raw)

    config.analysis_file.write_text(parsed.model_dump_json(indent=2), encoding="utf-8")
    (config.data_dir / f"analysis_{period}.json").write_text(parsed.model_dump_json(indent=2), encoding="utf-8")
    return {"analysis_file": str(config.analysis_file), "period": period, "repaired": repaired}


def run_eval_pipeline(config: PipelineConfig | None = None) -> dict:
    config = config or PipelineConfig()
    qfile = Path("eval/questions.yml")
    data = yaml.safe_load(qfile.read_text(encoding="utf-8"))

    total = 0
    ok = 0
    failures = []
    for q in data.get("questions", []):
        total += 1
        try:
            out = ask_llm_pipeline(q["question"], period=q.get("period"), config=config)
            parsed = json.loads(config.analysis_file.read_text(encoding="utf-8"))
            required = ["period", "executive_summary", "key_risks", "root_causes", "recommended_actions", "questions_to_management", "limitations"]
            for field in required:
                if field not in parsed:
                    raise ValueError(f"Missing field {field}")
            for item in parsed.get("key_risks", []):
                if not isinstance(item, dict):
                    raise ValueError("key_risks items must be objects with confidence/evidence_refs")
                if "confidence" not in item:
                    raise ValueError("Missing confidence in key_risks")
                if "evidence_refs" not in item:
                    raise ValueError("Missing evidence_refs in key_risks")

            for field in ["root_causes", "recommended_actions"]:
                for item in parsed.get(field, []):
                    if isinstance(item, dict):
                        if "confidence" not in item:
                            raise ValueError(f"Missing confidence in {field}")
                        if "evidence_refs" not in item:
                            raise ValueError(f"Missing evidence_refs in {field}")
            ok += 1
        except Exception as e:
            failures.append({"question": q, "error": str(e)})

    score = int((ok / total) * 100) if total else 0
    report = {"score": score, "total": total, "ok": ok, "failures": failures}
    out_dir = Path("eval")
    out_dir.mkdir(exist_ok=True)
    (out_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report
