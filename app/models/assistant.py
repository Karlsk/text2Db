from __future__ import annotations

from sqlalchemy import (
    Column, Integer, String,  ForeignKey
)
from sqlalchemy.orm import relationship

from .base import TimestampMixin, Base


class Assistant(Base, TimestampMixin):
    __tablename__ = "assistants"
    id = Column(Integer, primary_key=True)
    name = Column(String(128), nullable=False, unique=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    model_provider_id = Column(Integer, ForeignKey("model_providers.id"), nullable=True)
    model_name = Column(String(128), nullable=True)  # 具体模型名，如 gpt-4o-mini, qwen2.5, deepseek-chat 等

    dataset = relationship("Dataset", back_populates="assistants")
    model_provider = relationship("ModelProvider", back_populates="assistants")
    prompt_templates = relationship("PromptTemplate", back_populates="assistant", cascade="all, delete-orphan")
