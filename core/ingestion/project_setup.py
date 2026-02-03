"""
IronCore - Setup e Configuração de Projetos
"""
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
from sqlalchemy.orm import Session

from database.models import Project
from database.schemas import ProjectCreate, ProjectUpdate, ProjectResponse

logger = logging.getLogger(__name__)


class ProjectSetup:
    """Gerenciador de setup e configuração de projetos"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_project(self, project_data: ProjectCreate) -> Project:
        """
        Cria um novo projeto
        
        Args:
            project_data: Dados do projeto
            
        Returns:
            Projeto criado
        """
        # Verificar se projeto já existe
        existing = self.db.query(Project).filter(
            Project.name == project_data.name
        ).first()
        
        if existing:
            raise ValueError(f"Project with name '{project_data.name}' already exists")
        
        # Criar projeto
        db_project = Project(
            name=project_data.name,
            description=project_data.description,
            file_type=project_data.file_type.value,
            column_mapping=project_data.column_mapping,
            facts_to_extract=project_data.facts_to_extract,
            update_frequency=project_data.update_frequency.value,
            status="active",
        )
        
        self.db.add(db_project)
        self.db.commit()
        self.db.refresh(db_project)
        
        logger.info(f"Project created: {db_project.name} (ID: {db_project.id})")
        return db_project
    
    def get_project(self, project_id: int) -> Optional[Project]:
        """
        Busca projeto por ID
        
        Args:
            project_id: ID do projeto
            
        Returns:
            Projeto ou None
        """
        return self.db.query(Project).filter(Project.id == project_id).first()
    
    def get_project_by_name(self, name: str) -> Optional[Project]:
        """
        Busca projeto por nome
        
        Args:
            name: Nome do projeto
            
        Returns:
            Projeto ou None
        """
        return self.db.query(Project).filter(Project.name == name).first()
    
    def list_projects(
        self,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Project]:
        """
        Lista projetos
        
        Args:
            status: Filtrar por status
            skip: Número de registros para pular
            limit: Número máximo de registros
            
        Returns:
            Lista de projetos
        """
        query = self.db.query(Project)
        
        if status:
            query = query.filter(Project.status == status)
        
        return query.offset(skip).limit(limit).all()
    
    def update_project(
        self,
        project_id: int,
        update_data: ProjectUpdate
    ) -> Optional[Project]:
        """
        Atualiza projeto
        
        Args:
            project_id: ID do projeto
            update_data: Dados para atualizar
            
        Returns:
            Projeto atualizado ou None
        """
        project = self.get_project(project_id)
        
        if not project:
            return None
        
        # Atualizar campos fornecidos
        update_dict = update_data.model_dump(exclude_unset=True)
        
        for field, value in update_dict.items():
            if hasattr(project, field):
                # Converter enums para string se necessário
                if hasattr(value, 'value'):
                    value = value.value
                setattr(project, field, value)
        
        project.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(project)
        
        logger.info(f"Project updated: {project.name} (ID: {project.id})")
        return project
    
    def delete_project(self, project_id: int) -> bool:
        """
        Deleta projeto
        
        Args:
            project_id: ID do projeto
            
        Returns:
            True se deletado, False se não encontrado
        """
        project = self.get_project(project_id)
        
        if not project:
            return False
        
        self.db.delete(project)
        self.db.commit()
        
        logger.info(f"Project deleted: {project.name} (ID: {project.id})")
        return True
    
    def configure_column_mapping(
        self,
        project_id: int,
        mapping: Dict[str, str]
    ) -> Optional[Project]:
        """
        Configura mapeamento de colunas
        
        Args:
            project_id: ID do projeto
            mapping: Dict com mapeamento {nome_original: nome_normalizado}
            
        Returns:
            Projeto atualizado ou None
        """
        project = self.get_project(project_id)
        
        if not project:
            return None
        
        project.column_mapping = mapping
        project.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(project)
        
        logger.info(f"Column mapping configured for project: {project.name}")
        return project
    
    def configure_facts(
        self,
        project_id: int,
        facts: List[str]
    ) -> Optional[Project]:
        """
        Configura fatos a extrair
        
        Args:
            project_id: ID do projeto
            facts: Lista de fatos a extrair
            
        Returns:
            Projeto atualizado ou None
        """
        project = self.get_project(project_id)
        
        if not project:
            return None
        
        project.facts_to_extract = facts
        project.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(project)
        
        logger.info(f"Facts configured for project: {project.name}")
        return project
    
    def get_project_stats(self, project_id: int) -> Optional[Dict[str, Any]]:
        """
        Obtém estatísticas do projeto
        
        Args:
            project_id: ID do projeto
            
        Returns:
            Dict com estatísticas ou None
        """
        project = self.get_project(project_id)
        
        if not project:
            return None
        
        stats = {
            "project_id": project.id,
            "project_name": project.name,
            "status": project.status,
            "total_uploads": len(project.data_uploads),
            "total_analyses": len(project.analyses),
            "total_action_plans": len(project.action_plans),
            "pending_actions": len([
                ap for ap in project.action_plans 
                if ap.status == "pending"
            ]),
            "in_progress_actions": len([
                ap for ap in project.action_plans 
                if ap.status == "in_progress"
            ]),
            "completed_actions": len([
                ap for ap in project.action_plans 
                if ap.status == "completed"
            ]),
            "last_upload": max(
                [upload.uploaded_at for upload in project.data_uploads],
                default=None
            ),
            "last_analysis": project.last_analysis,
            "created_at": project.created_at,
            "updated_at": project.updated_at,
        }
        
        return stats
    
    def suggest_column_mapping(
        self,
        columns: List[str]
    ) -> Dict[str, str]:
        """
        Sugere mapeamento de colunas com base em padrões comuns
        
        Args:
            columns: Lista de nomes de colunas
            
        Returns:
            Dict com sugestões de mapeamento
        """
        # Padrões comuns de normalização
        common_patterns = {
            # Datas
            r'data|date|dt': 'date',
            r'data.*criacao|created.*at': 'created_date',
            r'data.*atualizacao|updated.*at': 'updated_date',
            
            # Identificadores
            r'id|codigo|code': 'id',
            r'nome|name': 'name',
            r'descricao|description|desc': 'description',
            
            # Valores
            r'valor|value|amount': 'value',
            r'quantidade|quantity|qty': 'quantity',
            r'preco|price': 'price',
            
            # Status
            r'status|estado|state': 'status',
            r'ativo|active': 'is_active',
            
            # Localização
            r'cidade|city': 'city',
            r'estado|state|uf': 'state',
            r'pais|country': 'country',
        }
        
        suggestions = {}
        
        for col in columns:
            col_lower = col.lower()
            
            # Tentar encontrar padrão
            for pattern, normalized in common_patterns.items():
                if any(p in col_lower for p in pattern.split('|')):
                    suggestions[col] = normalized
                    break
            
            # Se não encontrou padrão, normalizar nome
            if col not in suggestions:
                # Remover caracteres especiais e normalizar
                normalized = col.lower().replace(' ', '_').replace('-', '_')
                suggestions[col] = normalized
        
        return suggestions
