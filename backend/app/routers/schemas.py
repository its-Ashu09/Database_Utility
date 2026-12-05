from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.db.session import get_db
from app.models.project import Project
from app.models.schema_version import SchemaVersion
from app.schemas.schema_ir import SchemaIR
from app.services.ai_architect import generate_schema_with_ai
from app.services.diff_compiler import compile_schema_diff
from app.services.sql_compiler import compile_schema_to_sql
from app.services.templates import get_template_schema, list_templates
from app.services.validator import validate_schema

router = APIRouter(tags=["Schemas & Templates"])


class ApplyTemplateRequest(BaseModel):
    template_id: str


class AIGenerateRequest(BaseModel):
    prompt: str


@router.get("/templates")
def get_templates():
    return list_templates()


def _get_owned_project(project_id: str, user_id: str, db: Session) -> Project:
    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.owner_id == user_id)
        .first()
    )
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


@router.get("/projects/{project_id}/schemas")
def list_project_schemas(
    project_id: str,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_owned_project(project_id, current_user_id, db)
    versions = (
        db.query(SchemaVersion)
        .filter(SchemaVersion.project_id == project_id)
        .order_by(SchemaVersion.version_number.desc())
        .all()
    )
    return [
        {
            "id": v.id,
            "project_id": v.project_id,
            "version_number": v.version_number,
            "schema_json": v.schema_json,
            "compiled_sql": v.compiled_sql,
            "created_at": v.created_at,
        }
        for v in versions
    ]


@router.post("/projects/{project_id}/apply-template", status_code=status.HTTP_201_CREATED)
def apply_template(
    project_id: str,
    payload: ApplyTemplateRequest,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_owned_project(project_id, current_user_id, db)
    schema = get_template_schema(payload.template_id)
    if not schema:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template not found")

    latest = (
        db.query(SchemaVersion)
        .filter(SchemaVersion.project_id == project_id)
        .order_by(SchemaVersion.version_number.desc())
        .first()
    )
    next_version = (latest.version_number + 1) if latest else 1
    compiled_sql = compile_schema_to_sql(schema, target_db=project.target_db)

    version = SchemaVersion(
        project_id=project_id,
        version_number=next_version,
        schema_json=schema.model_dump(),
        compiled_sql=compiled_sql,
    )
    db.add(version)
    db.commit()
    db.refresh(version)

    return {
        "id": version.id,
        "project_id": version.project_id,
        "version_number": version.version_number,
        "schema_json": version.schema_json,
        "compiled_sql": version.compiled_sql,
        "created_at": version.created_at,
    }


@router.post("/projects/{project_id}/ai-generate", status_code=status.HTTP_201_CREATED)
def ai_generate_schema(
    project_id: str,
    payload: AIGenerateRequest,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_owned_project(project_id, current_user_id, db)
    latest = (
        db.query(SchemaVersion)
        .filter(SchemaVersion.project_id == project_id)
        .order_by(SchemaVersion.version_number.desc())
        .first()
    )
    current_schema = SchemaIR.model_validate(latest.schema_json) if latest else None

    try:
        generated_schema = generate_schema_with_ai(payload.prompt, current_schema)
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err))
    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI generation failed: {err}",
        )

    validation = validate_schema(generated_schema)
    if not validation.valid:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="; ".join(validation.errors),
        )

    next_version = (latest.version_number + 1) if latest else 1
    compiled_sql = compile_schema_to_sql(generated_schema, target_db=project.target_db)

    version = SchemaVersion(
        project_id=project_id,
        version_number=next_version,
        schema_json=generated_schema.model_dump(),
        compiled_sql=compiled_sql,
    )
    db.add(version)
    db.commit()
    db.refresh(version)

    return {
        "id": version.id,
        "project_id": version.project_id,
        "version_number": version.version_number,
        "schema_json": version.schema_json,
        "compiled_sql": version.compiled_sql,
        "created_at": version.created_at,
        "warnings": validation.warnings,
    }


@router.get("/projects/{project_id}/diff")
def get_schema_diff(
    project_id: str,
    from_version: int,
    to_version: int,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_owned_project(project_id, current_user_id, db)
    v_from = (
        db.query(SchemaVersion)
        .filter(SchemaVersion.project_id == project_id, SchemaVersion.version_number == from_version)
        .first()
    )
    v_to = (
        db.query(SchemaVersion)
        .filter(SchemaVersion.project_id == project_id, SchemaVersion.version_number == to_version)
        .first()
    )
    if not v_from or not v_to:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schema version not found")

    old_schema = SchemaIR.model_validate(v_from.schema_json)
    new_schema = SchemaIR.model_validate(v_to.schema_json)
    migration_sql = compile_schema_diff(old_schema, new_schema, target_db=project.target_db)
    return {
        "from_version": from_version,
        "to_version": to_version,
        "migration_sql": migration_sql,
    }


@router.post("/projects/{project_id}/schemas", status_code=status.HTTP_201_CREATED)
def save_schema_version(
    project_id: str,
    schema: SchemaIR,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_owned_project(project_id, current_user_id, db)
    latest = (
        db.query(SchemaVersion)
        .filter(SchemaVersion.project_id == project_id)
        .order_by(SchemaVersion.version_number.desc())
        .first()
    )
    next_version = (latest.version_number + 1) if latest else 1
    compiled_sql = compile_schema_to_sql(schema, target_db=project.target_db)

    version = SchemaVersion(
        project_id=project_id,
        version_number=next_version,
        schema_json=schema.model_dump(),
        compiled_sql=compiled_sql,
    )
    db.add(version)
    db.commit()
    db.refresh(version)

    return {
        "id": version.id,
        "project_id": version.project_id,
        "version_number": version.version_number,
        "schema_json": version.schema_json,
        "compiled_sql": version.compiled_sql,
        "created_at": version.created_at,
    }


@router.post("/projects/{project_id}/ai-generate", status_code=status.HTTP_201_CREATED)
def ai_generate_schema(
    project_id: str,
    payload: AIGenerateRequest,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_owned_project(project_id, current_user_id, db)
    latest = (
        db.query(SchemaVersion)
        .filter(SchemaVersion.project_id == project_id)
        .order_by(SchemaVersion.version_number.desc())
        .first()
    )
    current_schema = SchemaIR.model_validate(latest.schema_json) if latest else None

    try:
        generated_schema = generate_schema_with_ai(payload.prompt, current_schema)
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err))
    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI generation failed: {err}",
        )

    validation = validate_schema(generated_schema)
    if not validation.valid:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="; ".join(validation.errors),
        )

    next_version = (latest.version_number + 1) if latest else 1
    compiled_sql = compile_schema_to_sql(generated_schema, target_db=project.target_db)

    version = SchemaVersion(
        project_id=project_id,
        version_number=next_version,
        schema_json=generated_schema.model_dump(),
        compiled_sql=compiled_sql,
    )
    db.add(version)
    db.commit()
    db.refresh(version)

    return {
        "id": version.id,
        "project_id": version.project_id,
        "version_number": version.version_number,
        "schema_json": version.schema_json,
        "compiled_sql": version.compiled_sql,
        "created_at": version.created_at,
        "warnings": validation.warnings,
    }


@router.get("/projects/{project_id}/diff")
def get_schema_diff(
    project_id: str,
    from_version: int,
    to_version: int,
    current_user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_owned_project(project_id, current_user_id, db)
    v_from = (
        db.query(SchemaVersion)
        .filter(SchemaVersion.project_id == project_id, SchemaVersion.version_number == from_version)
        .first()
    )
    v_to = (
        db.query(SchemaVersion)
        .filter(SchemaVersion.project_id == project_id, SchemaVersion.version_number == to_version)
        .first()
    )
    if not v_from or not v_to:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schema version not found")

    old_schema = SchemaIR.model_validate(v_from.schema_json)
    new_schema = SchemaIR.model_validate(v_to.schema_json)
    migration_sql = compile_schema_diff(old_schema, new_schema, target_db=project.target_db)
    return {
        "from_version": from_version,
        "to_version": to_version,
        "migration_sql": migration_sql,
    }
