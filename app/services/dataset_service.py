# -----------------------------
# 数据集服务模块（DatasetService）
# -----------------------------
from typing import List
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.api_schemas import DatasetOut, DatasetIn
from app.models.dataset import Dataset
from app.models.db_connection import DbConnection
from app.db.crud import get_db, create_and_return

class DatasetService:
    """
    数据集服务类，封装与数据集相关的业务逻辑。
    """

    @staticmethod
    async def create_dataset(
        payload: DatasetIn,
        db: AsyncSession
    ) -> DatasetOut:
        """
        创建新的数据集。

        Args:
            payload: 包含数据集信息的输入数据。
            db: 异步数据库会话。

        Returns:
            创建的数据集信息。

        Raises:
            HTTPException: 如果输入数据无效或数据库操作失败。
        """
        try:
            db_connection = await db.get(DbConnection, payload.db_connection_id)
            if not db_connection:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="db_connection_id not exist"
                )
            obj = Dataset(**payload.dict())
            return await create_and_return(db, obj)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"创建数据集失败: {str(e)}"
            )

    @staticmethod
    async def list_datasets(
        db: AsyncSession
    ) -> List[DatasetOut]:
        """
        获取所有数据集列表。

        Args:
            db: 异步数据库会话。

        Returns:
            数据集列表。
        """
        result = await db.execute(select(Dataset))
        rows = result.scalars().all()
        return [DatasetOut.from_orm(r) for r in rows]

    @staticmethod
    async def get_dataset_by_did(
        did: int,
        db: AsyncSession
    ) -> DatasetOut:
        """
        根据 ID 获取数据集信息。

        Args:
            did: 数据集的 ID。
            db: 异步数据库会话。

        Returns:
            匹配的数据集信息。

        Raises:
            HTTPException: 如果未找到匹配的数据集。
        """
        result = await db.execute(
            select(Dataset).filter(Dataset.id == did)
        )
        row = result.scalar_one_or_none()
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的数据集"
            )
        return DatasetOut.from_orm(row)

    @staticmethod
    async def update_dataset(
        did: int,
        payload: DatasetIn,
        db: AsyncSession
    ) -> DatasetOut:
        """
        更新数据集信息。

        Args:
            did: 数据集的 ID。
            payload: 包含更新数据的输入。
            db: 异步数据库会话。

        Returns:
            更新后的数据集信息。

        Raises:
            HTTPException: 如果未找到匹配的数据集或更新失败。
        """
        obj = await db.get(Dataset, did)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的数据集"
            )
        try:
            for k, v in payload.dict().items():
                setattr(obj, k, v)
            await db.commit()
            await db.refresh(obj)
            return DatasetOut.from_orm(obj)
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"更新数据集失败: {str(e)}"
            )

    @staticmethod
    async def delete_dataset(
        did: int,
        db: AsyncSession
    ) -> None:
        """
        删除数据集。

        Args:
            did: 数据集的 ID。
            db: 异步数据库会话。

        Raises:
            HTTPException: 如果未找到匹配的数据集或删除失败。
        """
        obj = await db.get(Dataset, did)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的数据集"
            )
        try:
            await db.delete(obj)
            await db.commit()
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"删除数据集失败: {str(e)}"
            )