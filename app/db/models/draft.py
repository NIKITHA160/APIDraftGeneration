from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, String, DateTime, Integer, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from uuid import uuid4
from datetime import datetime

Base = declarative_base()

class AuthoringDoc(Base):
    __tablename__ = "authoring_docs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    title = Column(Text, nullable=False)

    type_id = Column(Integer, nullable=False)
    category_id = Column(Integer, nullable=False)
    # subcategory_id is optional; allow NULL since not all drafts require a subcategory
    subcategory_id = Column(Integer, nullable=True)
    domain_id = Column(Integer, nullable=False)

    created_by = Column(String, nullable=False)
    owner = Column(String, nullable=True)

    source = Column(String, nullable=True)
    status = Column(String, nullable=False, default="draft")
    sensitivity = Column(String, nullable=False, default="Internal")

    version = Column(Integer, nullable=False, default=0)
    abstract = Column(Text, nullable=True)
    override_reason = Column(Text, nullable=True)
    duplicate_confidence = Column(Integer, nullable=True)

    similar_doc_id = Column(UUID(as_uuid=True), nullable=True)

    storage_path_raw = Column(Text, nullable=True)
    storage_path_refined = Column(Text, nullable=True)
    storage_path_published = Column(Text, nullable=True)
    vector_ref = Column(Text, nullable=True)

    views = Column(Integer, nullable=False, default=0)
    rating = Column(Integer, nullable=True)

    last_updated = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
