"""
IronCore - Rotas de Upload de Arquivos
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
from pathlib import Path
import tempfile
import shutil

from database.schemas import DataUploadResponse
from database.models import DataUpload, Project
from core.ingestion.file_handler import FileHandler
from core.ingestion.project_setup import ProjectSetup
from api.dependencies import get_db
from config.settings import settings

router = APIRouter(prefix="/uploads", tags=["uploads"])


@router.post("/", response_model=DataUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    project_id: int = Form(...),
    db: Session = Depends(get_db)
):
    """
    Upload de arquivo para um projeto
    """
    # Verificar se projeto existe
    setup = ProjectSetup(db)
    project = setup.get_project(project_id)
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    # Criar arquivo temporário
    temp_file = None
    try:
        # Salvar arquivo temporariamente
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as temp:
            shutil.copyfileobj(file.file, temp)
            temp_file = Path(temp.name)
        
        # Validar arquivo
        file_handler = FileHandler()
        is_valid, error_message = file_handler.validate_file(temp_file)
        
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
        
        # Salvar arquivo no projeto
        saved_path, metadata = file_handler.save_upload(
            temp_file,
            project.name,
            file.filename
        )
        
        # Criar registro no banco
        db_upload = DataUpload(
            project_id=project_id,
            filename=file.filename,
            file_path=str(saved_path),
            file_size=metadata['file_size'],
            file_hash=metadata['file_hash'],
            status="uploaded"
        )
        
        db.add(db_upload)
        db.commit()
        db.refresh(db_upload)
        
        return db_upload
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading file: {str(e)}"
        )
    finally:
        # Limpar arquivo temporário
        if temp_file and temp_file.exists():
            temp_file.unlink()


@router.get("/{upload_id}", response_model=DataUploadResponse)
def get_upload(
    upload_id: int,
    db: Session = Depends(get_db)
):
    """Obtém detalhes de um upload"""
    upload = db.query(DataUpload).filter(DataUpload.id == upload_id).first()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Upload {upload_id} not found"
        )
    
    return upload


@router.get("/project/{project_id}", response_model=list[DataUploadResponse])
def list_uploads_by_project(
    project_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Lista uploads de um projeto"""
    uploads = db.query(DataUpload).filter(
        DataUpload.project_id == project_id
    ).offset(skip).limit(limit).all()
    
    return uploads


@router.post("/{upload_id}/process")
async def process_upload(
    upload_id: int,
    db: Session = Depends(get_db)
):
    """
    Processa um arquivo uploaded (parse e análise)
    """
    upload = db.query(DataUpload).filter(DataUpload.id == upload_id).first()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Upload {upload_id} not found"
        )
    
    if upload.status != "uploaded":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Upload already processed or in processing"
        )
    
    try:
        # Atualizar status
        upload.status = "processing"
        db.commit()
        
        # Parse arquivo
        file_handler = FileHandler()
        file_path = Path(upload.file_path)
        
        df, metadata = file_handler.parse_file(file_path)
        
        # Atualizar informações do upload
        upload.row_count = metadata['row_count']
        upload.column_count = metadata['column_count']
        upload.columns = metadata['columns']
        upload.data_types = metadata['data_types']
        upload.status = "processed"
        
        db.commit()
        db.refresh(upload)
        
        return {
            "message": "File processed successfully",
            "upload": upload,
            "metadata": metadata
        }
        
    except Exception as e:
        upload.status = "error"
        upload.error_message = str(e)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing file: {str(e)}"
        )


@router.get("/{upload_id}/preview")
async def preview_upload(
    upload_id: int,
    n_rows: int = 10,
    db: Session = Depends(get_db)
):
    """
    Gera preview dos dados do arquivo
    """
    upload = db.query(DataUpload).filter(DataUpload.id == upload_id).first()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Upload {upload_id} not found"
        )
    
    try:
        file_handler = FileHandler()
        file_path = Path(upload.file_path)
        
        preview = file_handler.preview_data(file_path, n_rows=n_rows)
        
        return preview
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating preview: {str(e)}"
        )


@router.delete("/{upload_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_upload(
    upload_id: int,
    db: Session = Depends(get_db)
):
    """Deleta um upload"""
    upload = db.query(DataUpload).filter(DataUpload.id == upload_id).first()
    
    if not upload:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Upload {upload_id} not found"
        )
    
    try:
        # Deletar arquivo físico
        file_path = Path(upload.file_path)
        if file_path.exists():
            file_path.unlink()
        
        # Deletar registro
        db.delete(upload)
        db.commit()
        
        return None
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting upload: {str(e)}"
        )
