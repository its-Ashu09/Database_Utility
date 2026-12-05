from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.db.session import get_db
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectResponse

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user),
) -> Project:
    """Create a new private project for the authenticated user."""
    project = Project(
        name=payload.name.strip(),
        description=payload.description,
        target_db=payload.target_db,
        owner_id=current_user_id,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("", response_model=list[ProjectResponse])
def list_projects(
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user),
) -> list[Project]:
    """Return all projects owned by the authenticated user, newest first."""
    return (
        db.query(Project)
        .filter(Project.owner_id == current_user_id)
        .order_by(Project.created_at.desc())
        .all()
    )


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user),
) -> Project:
    """Fetch a single project by ID, ensuring it belongs to the authenticated user."""
    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.owner_id == current_user_id)
        .first()
    )
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user_id: str = Depends(get_current_user),
) -> None:
    """Delete a project owned by the authenticated user."""
    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.owner_id == current_user_id)
        .first()
    )
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(project)
    db.commit()
