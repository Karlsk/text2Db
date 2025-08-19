# -----------------------------
# 数据库连接服务模块（DbConnectionService）
# -----------------------------
from typing import List
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.api_schemas import DbConnectionOut, DbConnectionIn
from app.models.db_connection import DbConnection
from app.db.crud import get_db, create_and_return

class DbConnectionService:
    """
    数据库连接服务类，封装与数据库连接相关的业务逻辑。
    """

    @staticmethod
    async def create_db_connection(
        payload: DbConnectionIn,
        db: AsyncSession
    ) -> DbConnectionOut:
        """
        创建新的数据库连接信息。

        Args:
            payload: 包含数据库连接信息的输入数据。
            db: 异步数据库会话。

        Returns:
            创建的数据库连接信息。

        Raises:
            HTTPException: 如果输入数据无效或数据库操作失败。
        """
        try:
            obj = DbConnection(**payload.dict())
            return await create_and_return(db, obj)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"创建数据库连接信息失败: {str(e)}"
            )

    @staticmethod
    async def list_db_connections(
        db: AsyncSession
    ) -> List[DbConnectionOut]:
        """
        获取所有数据库连接信息列表。

        Args:
            db: 异步数据库会话。

        Returns:
            数据库连接信息列表。
        """
        result = await db.execute(select(DbConnection))
        rows = result.scalars().all()
        return [DbConnectionOut.from_orm(r) for r in rows]

    @staticmethod
    async def get_db_connection_by_pid(
        pid: int,
        db: AsyncSession
    ) -> DbConnectionOut:
        """
        根据 ID 获取数据库连接信息。

        Args:
            pid: 数据库连接信息的 ID。
            db: 异步数据库会话。

        Returns:
            匹配的数据库连接信息。

        Raises:
            HTTPException: 如果未找到匹配的数据库连接信息。
        """
        result = await db.execute(
            select(DbConnection).filter(DbConnection.id == pid)
        )
        row = result.scalar_one_or_none()
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的数据库连接信息"
            )
        return DbConnectionOut.from_orm(row)

    @staticmethod
    async def update_db_connection(
        cid: int,
        payload: DbConnectionIn,
        db: AsyncSession
    ) -> DbConnectionOut:
        """
        更新数据库连接信息。

        Args:
            cid: 数据库连接信息的 ID。
            payload: 包含更新数据的输入。
            db: 异步数据库会话。

        Returns:
            更新后的数据库连接信息。

        Raises:
            HTTPException: 如果未找到匹配的数据库连接信息或更新失败。
        """
        obj = await db.get(DbConnection, cid)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的数据库连接信息"
            )
        try:
            for k, v in payload.dict().items():
                setattr(obj, k, v)
            await db.commit()
            await db.refresh(obj)
            return DbConnectionOut.from_orm(obj)
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"更新数据库连接信息失败: {str(e)}"
            )

    @staticmethod
    async def delete_db_connection(
        cid: int,
        db: AsyncSession
    ) -> None:
        """
        删除数据库连接信息。

        Args:
            cid: 数据库连接信息的 ID。
            db: 异步数据库会话。

        Raises:
            HTTPException: 如果未找到匹配的数据库连接信息或删除失败。
        """
        obj = await db.get(DbConnection, cid)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的数据库连接信息"
            )
        try:
            await db.delete(obj)
            await db.commit()
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"删除数据库连接信息失败: {str(e)}"
            )