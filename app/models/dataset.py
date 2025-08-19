from __future__ import annotations

from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import relationship

from .base import TimestampMixin, Base


class Dataset(Base, TimestampMixin):
    __tablename__ = "datasets"
    id = Column(Integer, primary_key=True)
    name = Column(String(128), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    db_connection_id = Column(Integer, ForeignKey("db_connections.id"), nullable=False)

    db_connection = relationship("DbConnection", back_populates="datasets")
    db_models = relationship("DbModel", back_populates="dataset", cascade="all, delete-orphan")
    glossary_terms = relationship("GlossaryTerm", back_populates="dataset", cascade="all, delete-orphan")
    fewshots = relationship("FewShotExample", back_populates="dataset", cascade="all, delete-orphan")
    assistants = relationship("Assistant", back_populates="dataset")


class DatasetModel(Base, TimestampMixin):
    __tablename__ = "dataset_models"
    id = Column(Integer, primary_key=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    name = Column(String(128), nullable=False)  # 模型名/表组名
    ddl = Column(Text, nullable=True)  # 直接保存 DDL 文本
    json_schema = Column(Text, nullable=True)  # 可选，用于保存结构化 Schema(JSON)

    dataset = relationship("Dataset", back_populates="dataset_models")
    __table_args__ = (UniqueConstraint("dataset_id", "name", name="uq_dataset_dbmodel"),)


class GlossaryTerm(Base, TimestampMixin):
    __tablename__ = "glossary_terms"
    id = Column(Integer, primary_key=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    term = Column(String(128), nullable=False)
    definition = Column(Text, nullable=False)

    dataset = relationship("Dataset", back_populates="glossary_terms")
    __table_args__ = (UniqueConstraint("dataset_id", "term", name="uq_dataset_term"),)


class FewShotExample(Base, TimestampMixin):
    __tablename__ = "fewshot_examples"
    id = Column(Integer, primary_key=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    user_question = Column(Text, nullable=False)
    target_sql = Column(Text, nullable=False)
    notes = Column(Text, nullable=True)

    dataset = relationship("Dataset", back_populates="fewshots")
