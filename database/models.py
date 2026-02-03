"""
IronCore - Modelos de Banco de Dados
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Project(Base):
    """Modelo de Projeto"""
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    file_type = Column(String(50), nullable=False)  # csv, xlsx, json, etc
    status = Column(String(50), default="active")  # active, paused, completed
    
    # Configurações
    column_mapping = Column(JSON, nullable=True)  # Mapeamento de colunas
    facts_to_extract = Column(JSON, nullable=True)  # Fatos a extrair
    update_frequency = Column(String(50), default="daily")  # daily, weekly, monthly
    
    # Metadados
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_analysis = Column(DateTime, nullable=True)
    
    # Relacionamentos
    data_uploads = relationship("DataUpload", back_populates="project", cascade="all, delete-orphan")
    analyses = relationship("Analysis", back_populates="project", cascade="all, delete-orphan")
    action_plans = relationship("ActionPlan", back_populates="project", cascade="all, delete-orphan")


class DataUpload(Base):
    """Modelo de Upload de Dados"""
    __tablename__ = "data_uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    
    # Informações do arquivo
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)  # em bytes
    file_hash = Column(String(64), nullable=False)  # SHA256
    
    # Metadados da análise
    row_count = Column(Integer, nullable=True)
    column_count = Column(Integer, nullable=True)
    columns = Column(JSON, nullable=True)
    data_types = Column(JSON, nullable=True)
    
    # Status
    status = Column(String(50), default="uploaded")  # uploaded, processing, processed, error
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)
    
    # Relacionamentos
    project = relationship("Project", back_populates="data_uploads")
    processed_data = relationship("ProcessedData", back_populates="upload", uselist=False)


class ProcessedData(Base):
    """Modelo de Dados Processados"""
    __tablename__ = "processed_data"
    
    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(Integer, ForeignKey("data_uploads.id"), nullable=False)
    
    # Dados processados
    normalized_path = Column(String(500), nullable=False)
    facts_extracted = Column(JSON, nullable=True)
    statistics = Column(JSON, nullable=True)
    quality_score = Column(Float, nullable=True)
    
    # Timestamps
    processed_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    upload = relationship("DataUpload", back_populates="processed_data")


class Analysis(Base):
    """Modelo de Análise AI"""
    __tablename__ = "analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    
    # Análise
    facts_input = Column(JSON, nullable=False)
    ai_analysis = Column(Text, nullable=False)
    insights = Column(JSON, nullable=True)
    risks = Column(JSON, nullable=True)
    opportunities = Column(JSON, nullable=True)
    
    # Metadados
    llm_model_version = Column(String(100), nullable=True)
    confidence_score = Column(Float, nullable=True)
    
    # Timestamps
    analyzed_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    project = relationship("Project", back_populates="analyses")
    action_plans = relationship("ActionPlan", back_populates="analysis")


class ActionPlan(Base):
    """Modelo de Plano de Ação"""
    __tablename__ = "action_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    analysis_id = Column(Integer, ForeignKey("analyses.id"), nullable=True)
    
    # Plano
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    priority = Column(String(50), nullable=False)  # high, medium, low
    category = Column(String(100), nullable=True)
    
    # Execução
    assigned_to = Column(String(255), nullable=True)
    due_date = Column(DateTime, nullable=True)
    status = Column(String(50), default="pending")  # pending, in_progress, completed, cancelled
    
    # Rastreamento
    progress = Column(Integer, default=0)  # 0-100%
    resources_needed = Column(JSON, nullable=True)
    success_metrics = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relacionamentos
    project = relationship("Project", back_populates="action_plans")
    analysis = relationship("Analysis", back_populates="action_plans")
    updates = relationship("ActionUpdate", back_populates="action_plan", cascade="all, delete-orphan")


class ActionUpdate(Base):
    """Modelo de Atualização de Ação"""
    __tablename__ = "action_updates"
    
    id = Column(Integer, primary_key=True, index=True)
    action_plan_id = Column(Integer, ForeignKey("action_plans.id"), nullable=False)
    
    # Atualização
    update_text = Column(Text, nullable=False)
    progress_change = Column(Integer, nullable=True)
    status_change = Column(String(50), nullable=True)
    
    # Metadados
    updated_by = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    action_plan = relationship("ActionPlan", back_populates="updates")

