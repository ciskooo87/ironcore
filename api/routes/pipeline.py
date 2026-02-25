from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from core.pipeline import PipelineConfig, build_views_pipeline, extract_facts_pipeline, ask_llm_pipeline

router = APIRouter(tags=["pipeline"])


class PipelineRunRequest(BaseModel):
    file_path: str
    entity: str | None = None


class AskRequest(BaseModel):
    question: str
    period: str | None = None


@router.post("/pipeline/run")
def run_pipeline(req: PipelineRunRequest):
    cfg = PipelineConfig()
    if req.entity:
        cfg.default_entity = req.entity
    try:
        summary = build_views_pipeline(req.file_path, config=cfg)
        facts = extract_facts_pipeline(views_dir=str(cfg.views_dir), config=cfg)
        return {
            "message": "pipeline_executed",
            "summary_views": str(cfg.summary_views_file),
            "facts_file": facts["facts_file"],
            "period": summary.get("period_analyzed"),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ai/ask")
def ask(req: AskRequest):
    cfg = PipelineConfig()
    try:
        out = ask_llm_pipeline(question=req.question, period=req.period, config=cfg)
        return {"message": "analysis_generated", **out}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
