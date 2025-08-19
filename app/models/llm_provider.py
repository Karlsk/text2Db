from __future__ import annotations
from sqlalchemy import (
    Column, Integer, String, Text
)
from sqlalchemy.orm import relationship

from .base import TimestampMixin, Base


class ModelProvider(Base, TimestampMixin):
    __tablename__ = "model_providers"
    id = Column(Integer, primary_key=True)
    name = Column(String(64), nullable=False)  # 如: openai, azure-openai, qwen-openai, deepseek-openai
    base_url = Column(String(255), nullable=True)  # 兼容 OpenAI API 的网关地址
    api_key = Column(String(255), nullable=True)  # 可留空，运行时从 ENV 读取也可
    extra = Column(Text, nullable=True)  # JSON 扩展，如 Azure 的 api_version 等

    assistants = relationship("Assistant", back_populates="model_provider")
