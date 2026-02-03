"""
IronCore - Rotas de Análise com IA
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from database.models import ProcessedData, Analysis, ActionPlan, Project
from database.schemas import AnalysisCreate, ActionPlanCreate
from core.ai.analyzer import AIAnalyzer
from core.ai.action_planner import ActionPlanner
from api.dependencies import get_db

router = APIRouter(prefix="/ai", tags=["ai_analysis"])


@router.post("/analyze/{processed_id}")
async def analyze_with_ai(
    processed_id: int,
    model: str = "llama2",
    db: Session = Depends(get_db)
):
    """
    Analisa dados processados usando IA
    
    Args:
        processed_id: ID dos dados processados
        model: Modelo LLM a usar (llama2, mistral, etc)
    """
    # Buscar dados processados
    processed = db.query(ProcessedData).filter(ProcessedData.id == processed_id).first()
    
    if not processed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Processed data {processed_id} not found"
        )
    
    # Buscar projeto
    upload = processed.upload
    project = upload.project
    
    try:
        # Inicializar analisador
        analyzer = AIAnalyzer(model=model)
        
        # Testar conexão
        if not analyzer.llm.test_connection():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LLM service not available. Make sure Ollama is running."
            )
        
        # Preparar contexto
        project_context = {
            "name": project.name,
            "description": project.description,
        }
        
        # Analisar fatos
        analysis_result = analyzer.analyze_facts(
            facts=processed.facts_extracted,
            project_context=project_context
        )
        
        # Salvar análise no banco
        db_analysis = Analysis(
            project_id=project.id,
            facts_input=processed.facts_extracted,
            ai_analysis=analysis_result["raw_analysis"],
            insights=analysis_result["insights"],
            risks=[],  # Pode ser expandido
            opportunities=analysis_result.get("recommendations", []),
            llm_model_version=model,
            confidence_score=0.85,  # Pode ser calculado
        )
        
        db.add(db_analysis)
        db.commit()
        db.refresh(db_analysis)
        
        return {
            "message": "AI analysis completed",
            "analysis_id": db_analysis.id,
            "analysis": {
                "summary": analysis_result["summary"],
                "insights": analysis_result["insights"],
                "anomalies": analysis_result["anomalies"],
                "recommendations": analysis_result["recommendations"],
            },
            "model_used": model,
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during AI analysis: {str(e)}"
        )


@router.get("/analysis/{analysis_id}")
def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """Obtém análise de IA por ID"""
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis {analysis_id} not found"
        )
    
    return {
        "id": analysis.id,
        "project_id": analysis.project_id,
        "ai_analysis": analysis.ai_analysis,
        "insights": analysis.insights,
        "opportunities": analysis.opportunities,
        "model_version": analysis.llm_model_version,
        "confidence_score": analysis.confidence_score,
        "analyzed_at": analysis.analyzed_at,
    }


@router.post("/generate-action-plan/{analysis_id}")
async def generate_action_plan(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """
    Gera plano de ação baseado na análise de IA
    
    Args:
        analysis_id: ID da análise
    """
    # Buscar análise
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis {analysis_id} not found"
        )
    
    try:
        # Inicializar componentes
        ai_analyzer = AIAnalyzer(model=analysis.llm_model_version or "llama2")
        action_planner = ActionPlanner()
        
        # Preparar dados da análise
        analysis_data = {
            "summary": analysis.ai_analysis[:500],  # Primeiros 500 chars
            "insights": analysis.insights or [],
            "recommendations": analysis.opportunities or [],
        }
        
        # Gerar ações com IA
        ai_actions = ai_analyzer.generate_action_plan(
            analysis=analysis_data,
            facts=analysis.facts_input
        )
        
        # Estruturar ações
        structured_actions = action_planner.create_action_plan(
            ai_actions=ai_actions,
            project_id=analysis.project_id,
            analysis_id=analysis_id
        )
        
        # Priorizar ações
        prioritized_actions = action_planner.prioritize_actions(structured_actions)
        
        # Salvar ações no banco
        db_actions = []
        for action_data in prioritized_actions:
            db_action = ActionPlan(
                project_id=action_data["project_id"],
                analysis_id=action_data["analysis_id"],
                title=action_data["title"],
                description=action_data["description"],
                priority=action_data["priority"],
                category=action_data["category"],
                due_date=action_data["due_date"],
                status=action_data["status"],
                progress=action_data["progress"],
                resources_needed=action_data.get("resources_needed"),
                success_metrics=action_data.get("success_metrics"),
            )
            db.add(db_action)
            db_actions.append(db_action)
        
        db.commit()
        
        # Refresh para obter IDs
        for action in db_actions:
            db.refresh(action)
        
        return {
            "message": "Action plan generated successfully",
            "analysis_id": analysis_id,
            "total_actions": len(db_actions),
            "actions": [
                {
                    "id": action.id,
                    "title": action.title,
                    "priority": action.priority,
                    "category": action.category,
                    "due_date": action.due_date,
                }
                for action in db_actions
            ]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating action plan: {str(e)}"
        )


@router.get("/project/{project_id}/analyses")
def list_project_analyses(
    project_id: int,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Lista análises de IA de um projeto"""
    analyses = db.query(Analysis).filter(
        Analysis.project_id == project_id
    ).order_by(Analysis.analyzed_at.desc()).offset(skip).limit(limit).all()
    
    return {
        "project_id": project_id,
        "total": len(analyses),
        "analyses": [
            {
                "id": a.id,
                "summary": a.ai_analysis[:200] + "..." if len(a.ai_analysis) > 200 else a.ai_analysis,
                "insights_count": len(a.insights or []),
                "model": a.llm_model_version,
                "analyzed_at": a.analyzed_at,
            }
            for a in analyses
        ]
    }


@router.get("/test-llm")
def test_llm_connection(model: str = "llama2"):
    """Testa conexão com o LLM"""
    try:
        analyzer = AIAnalyzer(model=model)
        
        # Testar conexão
        is_connected = analyzer.llm.test_connection()
        
        if not is_connected:
            return {
                "status": "disconnected",
                "message": "Could not connect to Ollama. Make sure it's running.",
                "suggestion": "Run: ollama serve"
            }
        
        # Listar modelos
        models = analyzer.llm.list_models()
        
        # Teste simples
        test_response = analyzer.llm.generate(
            prompt="Responda apenas 'OK' se você está funcionando corretamente.",
            temperature=0.1,
            max_tokens=10
        )
        
        return {
            "status": "connected",
            "message": "LLM is working correctly",
            "available_models": models,
            "current_model": model,
            "test_response": test_response,
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "suggestion": "Make sure Ollama is installed and running"
        }
