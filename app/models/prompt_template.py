from __future__ import annotations

from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import relationship

from .base import TimestampMixin, Base


class PromptTemplate(Base, TimestampMixin):
    __tablename__ = "prompt_templates"
    id = Column(Integer, primary_key=True)
    assistant_id = Column(Integer, ForeignKey("assistants.id"), nullable=False)
    name = Column(String(128), nullable=False)
    purpose = Column(String(64), nullable=False, default="nl2sql")  # system/nl2sql/validator/repair 等
    content = Column(Text, nullable=False)  # 模版内容，可含占位符

    assistant = relationship("Assistant", back_populates="prompt_templates")
    __table_args__ = (UniqueConstraint("assistant_id", "name", name="uq_assistant_prompt_name"),)
