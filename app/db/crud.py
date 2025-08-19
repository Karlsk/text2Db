from typing import Any, Type, TypeVar, Optional, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from .factory import DatabaseFactory
from app.utils.config import settings

T = TypeVar('T')


class CRUDBase:
    """CRUD基础类"""

    def __init__(self, model: Type[T], db_config: Optional[Dict[str, Any]] = None):
        self.model = model
        self.db_config = db_config or settings.DB_CONFIG
        self.db_type = settings.DB_TYPE
        self.db = DatabaseFactory.create(self.db_type)

    async def get(self, session: AsyncSession, id: Any) -> Optional[T]:
        """获取单个记录"""
        result = await session.execute(select(self.model).filter(self.model.id == id))
        return result.scalars().first()

    async def get_multi(self, session: AsyncSession, *, skip: int = 0, limit: int = 100) -> list[T]:
        """获取多个记录"""
        result = await session.execute(select(self.model).offset(skip).limit(limit))
        return result.scalars().all()

    async def create(self, session: AsyncSession, obj_in: dict[str, Any]) -> T:
        """创建记录"""
        db_obj = self.model(**obj_in)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def update(self, session: AsyncSession, db_obj: T, obj_in: dict[str, Any]) -> T:
        """更新记录"""
        for field in obj_in:
            setattr(db_obj, field, obj_in[field])
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def delete(self, session: AsyncSession, id: Any) -> None:
        """删除记录"""
        obj = await self.get(session, id)
        if obj:
            await session.delete(obj)
            await session.commit()


async def get_db(db_type: str = None, db_config: Dict[str, Any] = None) -> AsyncSession:
    """获取数据库会话"""
    db_type = db_type or settings.DB_TYPE
    db_config = db_config or settings.DB_CONFIG
    db = DatabaseFactory.create(db_type)
    await db.connect(db_config)
    try:
        yield db.get_session()
    finally:
        await db.disconnect()
