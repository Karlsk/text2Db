# -----------------------------
# FewShot 服务模块（FewShotService）
# -----------------------------
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.api_schemas import FewShotOut, FewShotIn
from app.models.dataset import Dataset, FewShotExample
from app.db.crud import get_db, create_and_return

class FewShotService:
    """
    FewShot 服务类，封装与 FewShot 示例相关的业务逻辑。
    """

    @staticmethod
    async def create_fewshot(
        payload: FewShotIn,
        db: AsyncSession
    ) -> FewShotOut:
        """
        创建新的 FewShot 示例。

        Args:
            payload: 包含 FewShot 信息的输入数据。
            db: 异步数据库会话。

        Returns:
            创建的 FewShot 示例。

        Raises:
            HTTPException: 如果输入数据无效或数据库操作失败。
        """
        try:
            dataset = await db.get(Dataset, payload.dataset_id)
            if not dataset:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="dataset_id not exist"
                )
            obj = FewShotExample(**payload.dict())
            return await create_and_return(db, obj)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"创建 FewShot 示例失败: {str(e)}"
            )

    @staticmethod
    async def list_fewshots(
        dataset_id: Optional[int] = None,
        db: AsyncSession = Depends(get_db)
    ) -> List[FewShotOut]:
        """
        获取所有 FewShot 示例列表。

        Args:
            dataset_id: 可选的数据集 ID，用于筛选。
            db: 异步数据库会话。

        Returns:
            FewShot 示例列表。
        """
        query = select(FewShotExample)
        if dataset_id:
            query = query.filter(FewShotExample.dataset_id == dataset_id)
        result = await db.execute(query)
        rows = result.scalars().all()
        return [FewShotOut.from_orm(r) for r in rows]

    @staticmethod
    async def get_fewshot_by_fid(
        fid: int,
        db: AsyncSession
    ) -> FewShotOut:
        """
        根据 ID 获取 FewShot 示例。

        Args:
            fid: FewShot 示例的 ID。
            db: 异步数据库会话。

        Returns:
            匹配的 FewShot 示例。

        Raises:
            HTTPException: 如果未找到匹配的 FewShot 示例。
        """
        result = await db.execute(
            select(FewShotExample).filter(FewShotExample.id == fid)
        )
        row = result.scalar_one_or_none()
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的 FewShot 示例"
            )
        return FewShotOut.from_orm(row)

    @staticmethod
    async def delete_fewshot(
        fid: int,
        db: AsyncSession
    ) -> None:
        """
        删除 FewShot 示例。

        Args:
            fid: FewShot 示例的 ID。
            db: 异步数据库会话。

        Raises:
            HTTPException: 如果未找到匹配的 FewShot 示例或删除失败。
        """
        obj = await db.get(FewShotExample, fid)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的 FewShot 示例"
            )
        try:
            await db.delete(obj)
            await db.commit()
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"删除 FewShot 示例失败: {str(e)}"
            )