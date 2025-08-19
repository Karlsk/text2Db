from __future__ import annotations

from sqlalchemy import (
    Column, Integer, Text, ForeignKey
)

from .base import TimestampMixin, Base


class QueryLog(Base, TimestampMixin):
    __tablename__ = "query_logs"
    id = Column(Integer, primary_key=True)
    assistant_id = Column(Integer, ForeignKey("assistants.id"), nullable=False)
    question = Column(Text, nullable=False)
    generated_sql = Column(Text, nullable=True)
    model_latency_ms = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
