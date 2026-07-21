from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

from app.models.base import Base, new_uuid, utcnow


class Project(Base):
    __tablename__ = "projects"

    id = Column(String(36), primary_key=True, default=new_uuid)
    title = Column(String(200), nullable=False)
    mode = Column(String(20), nullable=False, default="free")
    status = Column(String(20), nullable=False, default="idle")
    current_version_seq = Column(Integer, default=0)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

    original_asset = relationship(
        "OriginalAsset", back_populates="project", uselist=False
    )
    versions = relationship(
        "Version", back_populates="project", order_by="Version.seq"
    )


class OriginalAsset(Base):
    __tablename__ = "original_assets"

    id = Column(String(36), primary_key=True, default=new_uuid)
    project_id = Column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), unique=True
    )
    object_key = Column(String(500), nullable=False)
    mime = Column(String(50), nullable=False)
    width = Column(Integer, nullable=False)
    height = Column(Integer, nullable=False)
    size_bytes = Column(Integer, nullable=False)
    sha256 = Column(String(64), nullable=False)
    created_at = Column(DateTime, default=utcnow)

    project = relationship("Project", back_populates="original_asset")


class Version(Base):
    __tablename__ = "versions"

    id = Column(String(36), primary_key=True, default=new_uuid)
    project_id = Column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE")
    )
    seq = Column(Integer, nullable=False)
    note = Column(String(500), nullable=False, default="")
    operations_json = Column(Text, nullable=False)
    parent_seq = Column(Integer, nullable=True)
    preview_key = Column(String(500), nullable=True)
    status = Column(String(20), default="ready")
    created_at = Column(DateTime, default=utcnow)

    project = relationship("Project", back_populates="versions")

    __table_args__ = (
        UniqueConstraint("project_id", "seq", name="uq_project_version_seq"),
    )
