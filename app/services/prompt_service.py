# -----------------------------
# Prompt 模版服务模块（PromptService）
# -----------------------------
from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.api_schemas import PromptTemplateOut, PromptTemplateIn
from app.models.assistant import Assistant
from app.models.prompt_template import PromptTemplate
from app.db.crud import get_db, create_and_return

class PromptService:
    """
    Prompt 模版服务类，封装与 Prompt 模版相关的业务逻辑。
    """

    @staticmethod
    async def create_prompt(
        payload: PromptTemplateIn,
        db: AsyncSession
    ) -> PromptTemplateOut:
        """
        创建新的 Prompt 模版。

        Args:
            payload: 包含 Prompt 模版信息的输入数据。
            db: 异步数据库会话。

        Returns:
            创建的 Prompt 模版信息。

        Raises:
            HTTPException: 如果输入数据无效或数据库操作失败。
        """
        try:
            assistant = await db.get(Assistant, payload.assistant_id)
            if not assistant:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="assistant_id not exist"
                )
            obj = PromptTemplate(**payload.dict())
            return await create_and_return(db, obj)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"创建 Prompt 模版失败: {str(e)}"
            )

    @staticmethod
    async def list_prompts(
        assistant_id: Optional[int] = None,
        purpose: Optional[str] = None,
        db: AsyncSession = Depends(get_db)
    ) -> List[PromptTemplateOut]:
        """
        获取所有 Prompt 模版列表。

        Args:
            assistant_id: 可选的助手 ID，用于筛选。
            purpose: 可选的用途，用于筛选。
            db: 异步数据库会话。

        Returns:
            Prompt 模版列表。
        """
        query = select(PromptTemplate)
        if assistant_id:
            query = query.filter(PromptTemplate.assistant_id == assistant_id)
        if purpose:
            query = query.filter(PromptTemplate.purpose == purpose)
        result = await db.execute(query)
        rows = result.scalars().all()
        return [PromptTemplateOut.from_orm(r) for r in rows]

    @staticmethod
    async def get_prompt_by_pid(
        pid: int,
        db: AsyncSession
    ) -> PromptTemplateOut:
        """
        根据 ID 获取 Prompt 模版。

        Args:
            pid: Prompt 模版的 ID。
            db: 异步数据库会话。

        Returns:
            匹配的 Prompt 模版。

        Raises:
            HTTPException: 如果未找到匹配的 Prompt 模版。
        """
        result = await db.execute(
            select(PromptTemplate).filter(PromptTemplate.id == pid)
        )
        row = result.scalar_one_or_none()
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的 Prompt 模版"
            )
        return PromptTemplateOut.from_orm(row)

    @staticmethod
    async def update_prompt(
        pid: int,
        payload: PromptTemplateIn,
        db: AsyncSession
    ) -> PromptTemplateOut:
        """
        更新 Prompt 模版。

        Args:
            pid: Prompt 模版的 ID。
            payload: 包含更新数据的输入。
            db: 异步数据库会话。

        Returns:
            更新后的 Prompt 模版。

        Raises:
            HTTPException: 如果未找到匹配的 Prompt 模版或更新失败。
        """
        obj = await db.get(PromptTemplate, pid)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的 Prompt 模版"
            )
        try:
            for k, v in payload.dict().items():
                setattr(obj, k, v)
            await db.commit()
            await db.refresh(obj)
            return PromptTemplateOut.from_orm(obj)
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"更新 Prompt 模版失败: {str(e)}"
            )

    @staticmethod
    async def delete_prompt(
        pid: int,
        db: AsyncSession
    ) -> None:
        """
        删除 Prompt 模版。

        Args:
            pid: Prompt 模版的 ID。
            db: 异步数据库会话。

        Raises:
            HTTPException: 如果未找到匹配的 Prompt 模版或删除失败。
        """
        obj = await db.get(PromptTemplate, pid)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的 Prompt 模版"
            )
        try:
            await db.delete(obj)
            await db.commit()
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"删除 Prompt 模版失败: {str(e)}"
            )