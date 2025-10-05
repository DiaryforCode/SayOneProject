# app/main.py
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import select
from sqlalchemy import func
from typing import List
from app.db import init_db, get_session
from app.models import (Skill, SkillCreate, SkillRead, Resource, ResourceCreate,
                        ProgressEntry, ProgressCreate, ProgressStatus)
from sqlmodel import Session

app = FastAPI(title="killStack API (backend)")

# Allow local frontend (adjust origins in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to your frontend origin for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

# -------- Skills CRUD --------
@app.post("/skills/", response_model=SkillRead, status_code=status.HTTP_201_CREATED)
def create_skill(payload: SkillCreate, session: Session = Depends(get_session)):
    skill = Skill.from_orm(payload)
    session.add(skill)
    session.commit()
    session.refresh(skill)
    return skill

@app.get("/skills/", response_model=List[SkillRead])
def list_skills(session: Session = Depends(get_session)):
    skills = session.exec(select(Skill).order_by(Skill.created_at.desc())).all()
    return skills

@app.get("/skills/{skill_id}", response_model=SkillRead)
def get_skill(skill_id: int, session: Session = Depends(get_session)):
    skill = session.get(Skill, skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    return skill

@app.delete("/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_skill(skill_id: int, session: Session = Depends(get_session)):
    skill = session.get(Skill, skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    session.delete(skill)
    session.commit()
    return

# -------- Resources --------
@app.post("/skills/{skill_id}/resources", response_model=Resource, status_code=status.HTTP_201_CREATED)
def add_resource(skill_id: int, payload: ResourceCreate, session: Session = Depends(get_session)):
    if not session.get(Skill, skill_id):
        raise HTTPException(status_code=404, detail="Skill not found")
    r = Resource.from_orm(payload)
    r.skill_id = skill_id
    session.add(r)
    session.commit()
    session.refresh(r)
    return r

@app.get("/skills/{skill_id}/resources", response_model=List[Resource])
def list_resources(skill_id: int, session: Session = Depends(get_session)):
    resources = session.exec(select(Resource).where(Resource.skill_id == skill_id)).all()
    return resources

# -------- Progress --------
@app.post("/skills/{skill_id}/progress", response_model=ProgressEntry, status_code=status.HTTP_201_CREATED)
def add_progress(skill_id: int, payload: ProgressCreate, session: Session = Depends(get_session)):
    if not session.get(Skill, skill_id):
        raise HTTPException(status_code=404, detail="Skill not found")
    p = ProgressEntry(skill_id=skill_id, status=payload.status, hours_spent=payload.hours_spent, notes=payload.notes)
    session.add(p)
    session.commit()
    session.refresh(p)
    return p

@app.get("/skills/{skill_id}/progress", response_model=List[ProgressEntry])
def get_progress(skill_id: int, session: Session = Depends(get_session)):
    entries = session.exec(select(ProgressEntry).where(ProgressEntry.skill_id == skill_id).order_by(ProgressEntry.timestamp.desc())).all()
    return entries

# -------- Insights (simple) --------
@app.get("/insights/summary")
def insights(session: Session = Depends(get_session)):
    skills = session.exec(select(Skill)).all()
    progress_entries = session.exec(select(ProgressEntry)).all()

    total_skills = len(skills)
    total_hours = sum([p.hours_spent for p in progress_entries]) if progress_entries else 0.0
    completed_count = sum(1 for p in progress_entries if p.status == ProgressStatus.completed)
    inprogress_count = sum(1 for p in progress_entries if p.status == ProgressStatus.in_progress)

    # category-wise hours
    by_category = {}
    for s in skills:
        by_category.setdefault(s.category or "Uncategorized", 0.0)
    for p in progress_entries:
        skill = session.get(Skill, p.skill_id)
        cat = (skill.category or "Uncategorized") if skill else "Uncategorized"
        by_category[cat] = by_category.get(cat, 0.0) + p.hours_spent

    return {
        "total_skills": total_skills,
        "total_hours": total_hours,
        "completed_entries": completed_count,
        "inprogress_entries": inprogress_count,
        "by_category": [{"category": k, "hours": v} for k, v in by_category.items()]
    }
