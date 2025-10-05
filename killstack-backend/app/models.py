# app/models.py
from datetime import datetime
from enum import Enum
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship

class ResourceType(str, Enum):
    video = "video"
    course = "course"
    article = "article"
    book = "book"
    other = "other"

class ProgressStatus(str, Enum):
    not_started = "not-started"
    started = "started"
    in_progress = "in-progress"
    completed = "completed"

class SkillBase(SQLModel):
    name: str
    category: Optional[str] = None
    difficulty_rating: Optional[int] = None  # 1..5

class Skill(SkillBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    resources: List["Resource"] = Relationship(back_populates="skill")
    progress_entries: List["ProgressEntry"] = Relationship(back_populates="skill")

class SkillCreate(SkillBase):
    pass

class SkillRead(SkillBase):
    id: int
    created_at: datetime

class Resource(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    skill_id: int = Field(foreign_key="skill.id")
    resource_type: ResourceType
    platform: Optional[str] = None
    title: Optional[str] = None
    url: Optional[str] = None
    estimated_hours: Optional[float] = 0.0

    skill: Optional[Skill] = Relationship(back_populates="resources")

class ResourceCreate(SQLModel):
    resource_type: ResourceType
    platform: Optional[str] = None
    title: Optional[str] = None
    url: Optional[str] = None
    estimated_hours: Optional[float] = 0.0

class ProgressEntry(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    skill_id: int = Field(foreign_key="skill.id")
    status: ProgressStatus
    hours_spent: float = 0.0
    notes: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ProgressCreate(SQLModel):
    status: ProgressStatus
    hours_spent: float = 0.0
    notes: Optional[str] = None
