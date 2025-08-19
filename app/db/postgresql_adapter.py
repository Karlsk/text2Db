from typing import Any, Dict, List, Optional
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from .database import DatabaseInterface


class PostgreSQLAdapter(DatabaseInterface):
    """PostgreSQL数据库实现"""

    def __init__(self):
        self._engine = None
        self._session_factory = None

    async def connect(self, config: Dict[str, Any]) -> None:
        """建立PostgreSQL连接"""
        db_url = f"postgresql+asyncpg://{config['user']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}"
        self._engine = create_async_engine(db_url, echo=config.get('echo', False))
        self._session_factory = sessionmaker(
            self._engine, expire_on_commit=False, class_=AsyncSession
        )

    async def disconnect(self) -> None:
        """关闭PostgreSQL连接"""
        if self._engine:
            await self._engine.dispose()

    async def execute_query(self, query: str, params: Optional[Dict] = None) -> List[Dict]:
        """执行PostgreSQL查询"""
        async with self._session_factory() as session:
            result = await session.execute(query, params or {})
            return [dict(row) for row in result]

    async def execute_command(self, command: str, params: Optional[Dict] = None) -> int:
        """执行PostgreSQL命令"""
        async with self._session_factory() as session:
            result = await session.execute(command, params or {})
            await session.commit()
            return result.rowcount

    def get_session(self) -> AsyncSession:
        """获取PostgreSQL会话"""
        return self._session_factory()
