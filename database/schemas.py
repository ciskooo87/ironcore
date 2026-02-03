"""
IronCore - Schemas Pydantic para validação
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, List, Any
from datetime import datetime
from enum import Enum


# Enums
class FileType(str, Enum):
    CSV = "csv"
    XLSX = "xlsx"
    XLS = "xls"
    JSON = "json"
    TXT = "txt"


class ProjectStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"


class UpdateFrequency(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class Priority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ActionStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# Project Schemas
class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    file_type: FileType
    column_mapping: Optional[Dict[str, str]] = None
    facts_to_extract: Optional[List[str]] = None
    update_frequency: UpdateFrequency = UpdateFrequency.DAILY


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[ProjectStatus] = None
    column_mapping: Optional[Dict[str, str]] = None
    facts_to_extract: Optional[List[str]] = None
    update_frequency: Optional[UpdateFrequency] = None


class ProjectResponse(ProjectBase):
    id: int
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime
    last_analysis: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# Data Upload Schemas
class DataUploadBase(BaseModel):
    filename: str
    file_size: int


class DataUploadCreate(DataUploadBase):
    project_id: int
    file_path: str
    file_hash: str


class DataUploadResponse(DataUploadBase):
    id: int
    project_id: int
    row_count: Optional[int] = None
    column_count: Optional[int] = None
    columns: Optional[List[str]] = None
    data_types: Optional[Dict[str, str]] = None
    status: str
    error_message: Optional[str] = None
    uploaded_at: datetime
    processed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# Processed Data Schemas
class ProcessedDataResponse(BaseModel):
    id: int
    upload_id: int
    facts_extracted: Optional[Dict[str, Any]] = None
    statistics: Optional[Dict[str, Any]] = None
    quality_score: Optional[float] = None
    processed_at: datetime
    
    class Config:
        from_attributes = True


# Analysis Schemas
class AnalysisCreate(BaseModel):
    project_id: int
    facts_input: Dict[str, Any]
    ai_analysis: str
    insights: Optional[List[Dict[str, Any]]] = None
    risks: Optional[List[Dict[str, Any]]] = None
    opportunities: Optional[List[Dict[str, Any]]] = None
    llm_model_version: Optional[str] = None
    confidence_score: Optional[float] = None


class AnalysisResponse(AnalysisCreate):
    id: int
    analyzed_at: datetime
    
    class Config:
        from_attributes = True


# Action Plan Schemas
class ActionPlanCreate(BaseModel):
    project_id: int
    analysis_id: Optional[int] = None
    title: str = Field(..., min_length=1, max_length=255)
    description: str
    priority: Priority
    category: Optional[str] = None
    assigned_to: Optional[str] = None
    due_date: Optional[datetime] = None
    resources_needed: Optional[List[str]] = None
    success_metrics: Optional[List[str]] = None


class ActionPlanUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    priority: Optional[Priority] = None
    assigned_to: Optional[str] = None
    due_date: Optional[datetime] = None
    status: Optional[ActionStatus] = None
    progress: Optional[int] = Field(None, ge=0, le=100)
    resources_needed: Optional[List[str]] = None
    success_metrics: Optional[List[str]] = None


class ActionPlanResponse(ActionPlanCreate):
    id: int
    status: ActionStatus
    progress: int
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# Action Update Schemas
class ActionUpdateCreate(BaseModel):
    action_plan_id: int
    update_text: str
    progress_change: Optional[int] = Field(None, ge=-100, le=100)
    status_change: Optional[ActionStatus] = None
    updated_by: Optional[str] = None


class ActionUpdateResponse(ActionUpdateCreate):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# File Upload Schema
class FileUploadRequest(BaseModel):
    project_id: int
    
    @field_validator('project_id')
    @classmethod
    def validate_project_id(cls, v):
        if v <= 0:
            raise ValueError('project_id must be positive')
        return v

