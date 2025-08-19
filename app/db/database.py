from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import QueuePool


class DatabaseInterface(ABC):
    """数据库操作抽象接口"""

    def __init__(self):
        self._engine = None
        self._sessionmaker = None

    @abstractmethod
    async def connect(self, config: Dict[str, Any]) -> None:
        """连接数据库并初始化连接池"""
        self._engine = create_async_engine(
            config["url"],
            poolclass=QueuePool,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
        )
        self._sessionmaker = async_sessionmaker(self._engine, expire_on_commit=False)

    @abstractmethod
    async def disconnect(self) -> None:
        """断开数据库连接并清理连接池"""
        if self._engine:
            await self._engine.dispose()

    @abstractmethod
    async def execute_query(self, query: str, params: Optional[Dict] = None) -> List[Dict]:
        """执行查询"""
        pass

    @abstractmethod
    async def execute_command(self, command: str, params: Optional[Dict] = None) -> int:
        """执行非查询语句"""
        pass

    def get_session(self) -> AsyncSession:
        """从连接池获取异步会话"""
        if not self._sessionmaker:
            raise RuntimeError("Database not connected")
        return self._sessionmaker()
