# -----------------------------
# 术语服务模块（GlossaryService）
# -----------------------------
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.api_schemas import GlossaryTermOut, GlossaryTermIn
from app.models.dataset import GlossaryTerm, Dataset
from app.db.crud import get_db, create_and_return

class GlossaryService:
    """
    术语服务类，封装与术语相关的业务逻辑。
    """

    @staticmethod
    async def create_glossary(
        payload: GlossaryTermIn,
        db: AsyncSession
    ) -> GlossaryTermOut:
        """
        创建新的术语。

        Args:
            payload: 包含术语信息的输入数据。
            db: 异步数据库会话。

        Returns:
            创建的术语信息。

        Raises:
            HTTPException: 如果输入数据无效或数据库操作失败。
        """
        try:
            dataset = await db.get(Dataset, payload.dataset_id)
            if not dataset:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="指定的数据集不存在"
                )
            
            term = GlossaryTerm(**payload.dict())
            return await create_and_return(db, term)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建术语失败: {str(e)}"
            )

    @staticmethod
    async def list_glossary(
        dataset_id: Optional[int] = None,
        db: AsyncSession = Depends(get_db)
    ) -> List[GlossaryTermOut]:
        """
        获取术语列表。

        Args:
            dataset_id: 可选的数据集ID，用于筛选。
            db: 异步数据库会话。

        Returns:
            术语列表。
        """
        query = select(GlossaryTerm)
        if dataset_id:
            query = query.where(GlossaryTerm.dataset_id == dataset_id)
        
        result = await db.execute(query)
        terms = result.scalars().all()
        return [GlossaryTermOut.from_orm(term) for term in terms]

    @staticmethod
    async def get_glossary_by_gid(
        gid: int,
        db: AsyncSession
    ) -> GlossaryTermOut:
        """
        根据ID获取术语详情。

        Args:
            gid: 术语ID。
            db: 异步数据库会话。

        Returns:
            术语详情。

        Raises:
            HTTPException: 如果术语不存在。
        """
        term = await db.get(GlossaryTerm, gid)
        if not term:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="指定的术语不存在"
            )
        return GlossaryTermOut.from_orm(term)

    @staticmethod
    async def update_glossary(
        gid: int,
        payload: GlossaryTermIn,
        db: AsyncSession
    ) -> GlossaryTermOut:
        """
        更新术语信息。

        Args:
            gid: 术语ID。
            payload: 包含更新数据的输入。
            db: 异步数据库会话。

        Returns:
            更新后的术语信息。

        Raises:
            HTTPException: 如果术语不存在或更新失败。
        """
        try:
            term = await db.get(GlossaryTerm, gid)
            if not term:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="指定的术语不存在"
                )
            
            dataset = await db.get(Dataset, payload.dataset_id)
            if not dataset:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="指定的数据集不存在"
                )
            
            term.dataset_id = payload.dataset_id
            term.term = payload.term
            term.definition = payload.definition
            
            await db.commit()
            await db.refresh(term)
            return GlossaryTermOut.from_orm(term)
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"更新术语失败: {str(e)}"
            )

    @staticmethod
    async def delete_glossary(
        gid: int,
        db: AsyncSession
    ) -> None:
        """
        删除术语。

        Args:
            gid: 术语ID。
            db: 异步数据库会话。

        Raises:
            HTTPException: 如果术语不存在或删除失败。
        """
        try:
            term = await db.get(GlossaryTerm, gid)
            if not term:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="指定的术语不存在"
                )
            
            await db.delete(term)
            await db.commit()
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除术语失败: {str(e)}"
            )