from __future__ import annotations

from sqlalchemy import (
    Column, Integer, String
)
from sqlalchemy.orm import relationship

from .base import TimestampMixin, Base


class DbConnection(Base, TimestampMixin):
    __tablename__ = "db_connections"
    id = Column(Integer, primary_key=True)
    name = Column(String(64), nullable=False, unique=True)  # 连接名
    driver = Column(String(64), nullable=False, default="mysql+pymysql")
    host = Column(String(128), nullable=False)
    port = Column(Integer, nullable=False, default=3306)
    username = Column(String(64), nullable=False)
    password = Column(String(255), nullable=False)
    database = Column(String(64), nullable=False)
    params = Column(String(255), nullable=True)  # 额外参数，如 charset=utf8mb4

    datasets = relationship("Dataset", back_populates="db_connection")

    @property
    def sqlalchemy_url(self) -> str:
        base = f"{self.driver}://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"
        if self.params:
            return base + ("?" + self.params)
        return base
