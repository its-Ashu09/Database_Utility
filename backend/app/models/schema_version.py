from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.sql import func
import uuid

from app.db.session import Base


class SchemaVersion(Base):
    __tablename__ = "schema_versions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    schema_json = Column(JSON, nullable=False)
    compiled_sql = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
