from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from uuid import UUID
import os

from app.db import get_db
from app import models, schemas

from app.services.llm import generate_health_summary
from app.services.auth import verify_token

from dotenv import load_dotenv

load_dotenv()

MAX_LOGS_FOR_SUMMARY = os.getenv("MAX_LOGS_FOR_SUMMARY")

router = APIRouter(
    prefix="/agents",
    tags=["Agents"],
    dependencies=[Depends(verify_token)]
)


@router.post("/", response_model=schemas.AgentResponse)
def create_agent(agent: schemas.AgentCreate, db: Session = Depends(get_db)):
    # Create agent
    new_agent = models.Agent(
        name=agent.name,
        type=agent.type
    )
    db.add(new_agent)
    db.commit()
    db.refresh(new_agent)
    # Insert initial status log
    status_log = models.AgentStatusLog(
        agent_id=new_agent.id,
        status=agent.status
    )
    db.add(status_log)
    db.commit()
    db.refresh(new_agent)
    return {
        **new_agent.__dict__,
        "current_status": agent.status,
        "summary": None
    }

@router.patch("/{agent_id}/status")
def update_agent_status(
    agent_id: UUID,
    update: schemas.AgentStatusUpdate,
    db: Session = Depends(get_db)
):
    # Check if agent exists
    agent = db.query(models.Agent).filter(models.Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    # Insert new status log
    status_log = models.AgentStatusLog(
        agent_id=agent_id,
        status=update.status
    )
    db.add(status_log)
    # Update last_updated
    agent.last_updated = func.now()  # explicitly set timestamp
    db.commit()
    return {"message": "Status updated successfully"}

@router.get("/{agent_id}", response_model=schemas.AgentResponse)
def get_agent(agent_id: UUID, db: Session = Depends(get_db)):
    agent = db.query(models.Agent).filter(models.Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    logs = (
        db.query(models.AgentStatusLog)
        .filter(models.AgentStatusLog.agent_id == agent_id)
        .order_by(models.AgentStatusLog.timestamp.desc())
        .limit(MAX_LOGS_FOR_SUMMARY)
        .all()
    )
    # Reverse for chronological order
    logs = list(reversed(logs))
    status_list = [log.status for log in logs]
    latest_status = status_list[-1] if status_list else None
    summary = (
        generate_health_summary(status_list)
        if status_list
        else "No recent activity"
    )
    return {
        **agent.__dict__,
        "current_status": latest_status,
        "summary": summary
    }

@router.get("/{agent_id}/logs")
def get_agent_logs(agent_id: UUID, db: Session = Depends(get_db)):
    agent = db.query(models.Agent).filter(models.Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    logs = (
        db.query(models.AgentStatusLog)
        .filter(models.AgentStatusLog.agent_id == agent_id)
        .order_by(models.AgentStatusLog.timestamp)
        .all()
    )
    return [
        {
            "status": log.status,
            "timestamp": log.timestamp
        }
        for log in logs
    ]

@router.delete("/{agent_id}")
def delete_agent(agent_id: UUID, db: Session = Depends(get_db)):
    agent = db.query(models.Agent).filter(models.Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    db.delete(agent)
    db.commit()

    return {"message": "Agent deleted successfully"}

@router.get("/", response_model=list[schemas.AgentResponse])
def get_all_agents(db: Session = Depends(get_db)):
    agents = db.query(models.Agent).all()
    result = []
    for agent in agents:
        logs = (
            db.query(models.AgentStatusLog)
            .filter(models.AgentStatusLog.agent_id == agent.id)
            .order_by(models.AgentStatusLog.timestamp.desc())
            .limit(MAX_LOGS_FOR_SUMMARY)
            .all()
        )
        status_list = [log.status for log in logs]
        latest_status = status_list[-1] if status_list else None
        result.append({
            **agent.__dict__,
            "current_status": latest_status,
            "summary": None
        })

    return result