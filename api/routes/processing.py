"""
IronCore - Rotas de Processamento
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional
from pathlib import Path
import pandas as pd

from database.models import DataUpload, ProcessedData, Project
from core.ingestion.file_handler import FileHandler
from core.processing.pipeline import ProcessingPipeline
from api.dependencies import get_db
from config.settings import settings

router = APIRouter(prefix="/processing", tags=["processing"])


@router.post("/upload/{upload_id}/process")
async def process_upload(
    upload_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Processa um upload através do pipeline completo
    """
    # Buscar upload
    upload = db.query(DataUpload).filter(DataUpload.id == upload_id).first()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Upload {upload_id} not found"
        )
    
    # Buscar projeto
    project = db.query(Project).filter(Project.id == upload.project_id).first()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {upload.project_id} not found"
        )
    
    # Verificar se já foi processado
    existing_processed = db.query(ProcessedData).filter(
        ProcessedData.upload_id == upload_id
    ).first()
    
    if existing_processed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Upload already processed. Use reprocess endpoint to process again."
        )
    
    try:
        # Atualizar status
        upload.status = "processing"
        db.commit()
        
        # Carregar dados
        file_handler = FileHandler()
        file_path = Path(upload.file_path)
        df, metadata = file_handler.parse_file(file_path)
        
        # Atualizar metadados do upload
        upload.row_count = metadata['row_count']
        upload.column_count = metadata['column_count']
        upload.columns = metadata['columns']
        upload.data_types = metadata['data_types']
        db.commit()
        
        # Configurar pipeline
        project_config = {
            "name": project.name,
            "column_mapping": project.column_mapping,
            "facts_to_extract": project.facts_to_extract,
            "normalization_rules": None,  # Pode ser adicionado ao modelo Project
            "validation_rules": None,      # Pode ser adicionado ao modelo Project
        }
        
        # Processar
        pipeline = ProcessingPipeline()
        
        # Definir caminho para salvar
        save_path = settings.PROCESSED_DATA_DIR / project.name / f"processed_{upload_id}.csv"
        
        results = pipeline.process(df, project_config, save_path=save_path)
        
        # Salvar resultados processados
        processed = ProcessedData(
            upload_id=upload_id,
            normalized_path=str(save_path),
            facts_extracted=results.get("facts"),
            statistics=results.get("analysis"),
            quality_score=results.get("quality_score"),
        )
        
        db.add(processed)
        
        # Atualizar status do upload
        upload.status = "processed"
        upload.processed_at = pd.Timestamp.now()
        
        db.commit()
        db.refresh(processed)
        
        return {
            "message": "Processing completed successfully",
            "upload_id": upload_id,
            "processed_id": processed.id,
            "quality_score": processed.quality_score,
            "facts_count": len(results.get("facts", {}).get("extracted_facts", {})),
            "results_summary": {
                "original_rows": results.get("original_row_count"),
                "processed_rows": results.get("normalized_row_count"),
                "quality_classification": results.get("validation", {}).get("quality_classification"),
                "steps_completed": results.get("steps_completed", []),
            }
        }
        
    except Exception as e:
        upload.status = "error"
        upload.error_message = str(e)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing upload: {str(e)}"
        )


@router.get("/processed/{processed_id}")
def get_processed_data(
    processed_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtém dados processados
    """
    processed = db.query(ProcessedData).filter(ProcessedData.id == processed_id).first()
    
    if not processed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Processed data {processed_id} not found"
        )
    
    return {
        "id": processed.id,
        "upload_id": processed.upload_id,
        "facts_extracted": processed.facts_extracted,
        "quality_score": processed.quality_score,
        "processed_at": processed.processed_at,
    }


@router.get("/processed/{processed_id}/facts")
def get_extracted_facts(
    processed_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtém apenas os fatos extraídos
    """
    processed = db.query(ProcessedData).filter(ProcessedData.id == processed_id).first()
    
    if not processed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Processed data {processed_id} not found"
        )
    
    return processed.facts_extracted


@router.get("/processed/{processed_id}/quality")
def get_quality_report(
    processed_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtém relatório de qualidade detalhado
    """
    processed = db.query(ProcessedData).filter(ProcessedData.id == processed_id).first()
    
    if not processed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Processed data {processed_id} not found"
        )
    
    # Extrair informações de qualidade das estatísticas
    stats = processed.statistics or {}
    quality_info = stats.get("data_quality", {})
    
    return {
        "quality_score": processed.quality_score,
        "quality_details": quality_info,
        "processed_at": processed.processed_at,
    }


@router.get("/processed/{processed_id}/download")
async def download_processed_data(
    processed_id: int,
    db: Session = Depends(get_db)
):
    """
    Download dos dados processados
    """
    from fastapi.responses import FileResponse
    
    processed = db.query(ProcessedData).filter(ProcessedData.id == processed_id).first()
    
    if not processed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Processed data {processed_id} not found"
        )
    
    file_path = Path(processed.normalized_path)
    
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Processed file not found on disk"
        )
    
    return FileResponse(
        path=file_path,
        media_type='text/csv',
        filename=file_path.name
    )


@router.post("/upload/{upload_id}/analyze")
async def analyze_upload(
    upload_id: int,
    db: Session = Depends(get_db)
):
    """
    Apenas analisa o upload sem processar completamente
    """
    upload = db.query(DataUpload).filter(DataUpload.id == upload_id).first()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Upload {upload_id} not found"
        )
    
    try:
        # Carregar dados
        file_handler = FileHandler()
        file_path = Path(upload.file_path)
        df, metadata = file_handler.parse_file(file_path)
        
        # Apenas analisar
        from core.processing.analyzer import DataAnalyzer
        analyzer = DataAnalyzer()
        analysis = analyzer.analyze(df)
        
        return {
            "upload_id": upload_id,
            "analysis": analysis,
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing upload: {str(e)}"
        )


@router.post("/upload/{upload_id}/validate")
async def validate_upload(
    upload_id: int,
    db: Session = Depends(get_db)
):
    """
    Apenas valida a qualidade do upload
    """
    upload = db.query(DataUpload).filter(DataUpload.id == upload_id).first()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Upload {upload_id} not found"
        )
    
    try:
        # Carregar dados
        file_handler = FileHandler()
        file_path = Path(upload.file_path)
        df, metadata = file_handler.parse_file(file_path)
        
        # Validar
        from core.processing.validator import DataValidator
        validator = DataValidator()
        validation = validator.validate(df)
        
        # Gerar relatório textual
        quality_report = validator.generate_quality_report(validation)
        
        return {
            "upload_id": upload_id,
            "validation": validation,
            "quality_report": quality_report,
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error validating upload: {str(e)}"
        )


@router.get("/project/{project_id}/processed-history")
def get_project_processed_history(
    project_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Histórico de processamentos de um projeto
    """
    # Buscar todos os uploads do projeto
    uploads = db.query(DataUpload).filter(
        DataUpload.project_id == project_id
    ).all()
    
    upload_ids = [u.id for u in uploads]
    
    # Buscar dados processados
    processed_list = db.query(ProcessedData).filter(
        ProcessedData.upload_id.in_(upload_ids)
    ).order_by(ProcessedData.processed_at.desc()).offset(skip).limit(limit).all()
    
    return {
        "project_id": project_id,
        "total_processed": len(processed_list),
        "history": [
            {
                "processed_id": p.id,
                "upload_id": p.upload_id,
                "quality_score": p.quality_score,
                "processed_at": p.processed_at,
                "facts_count": len(p.facts_extracted.get("extracted_facts", {})) if p.facts_extracted else 0,
            }
            for p in processed_list
        ]
    }
