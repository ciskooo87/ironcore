"""
IronCore - Rotas de Projetos
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from database.schemas import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
)
from core.ingestion.project_setup import ProjectSetup
from api.dependencies import get_db

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db)
):
    """Cria um novo projeto"""
    setup = ProjectSetup(db)
    
    try:
        db_project = setup.create_project(project)
        return db_project
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=List[ProjectResponse])
def list_projects(
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Lista todos os projetos"""
    setup = ProjectSetup(db)
    projects = setup.list_projects(status=status, skip=skip, limit=limit)
    return projects


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    """Obtém detalhes de um projeto"""
    setup = ProjectSetup(db)
    project = setup.get_project(project_id)
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    return project


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    update_data: ProjectUpdate,
    db: Session = Depends(get_db)
):
    """Atualiza um projeto"""
    setup = ProjectSetup(db)
    project = setup.update_project(project_id, update_data)
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    """Deleta um projeto"""
    setup = ProjectSetup(db)
    success = setup.delete_project(project_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    return None


@router.get("/{project_id}/stats")
def get_project_stats(
    project_id: int,
    db: Session = Depends(get_db)
):
    """Obtém estatísticas do projeto"""
    setup = ProjectSetup(db)
    stats = setup.get_project_stats(project_id)
    
    if not stats:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    return stats


@router.put("/{project_id}/column-mapping")
def configure_column_mapping(
    project_id: int,
    mapping: dict,
    db: Session = Depends(get_db)
):
    """Configura mapeamento de colunas"""
    setup = ProjectSetup(db)
    project = setup.configure_column_mapping(project_id, mapping)
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    return {"message": "Column mapping configured successfully"}


@router.put("/{project_id}/facts")
def configure_facts(
    project_id: int,
    facts: List[str],
    db: Session = Depends(get_db)
):
    """Configura fatos a extrair"""
    setup = ProjectSetup(db)
    project = setup.configure_facts(project_id, facts)
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project {project_id} not found"
        )
    
    return {"message": "Facts configured successfully"}
