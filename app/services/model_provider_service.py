# -----------------------------
# 模型连接服务模块（ModelProviderService）
# -----------------------------
import json
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.api_schemas import ModelProviderOut, ModelProviderIn
from app.models.llm_provider import ModelProvider
from app.db.crud import get_db, create_and_return

class ModelProviderService:
    """
    模型连接服务类，封装与模型连接相关的业务逻辑。
    """

    @staticmethod
    def serialize_extra(extra: Optional[Dict[str, Any]]) -> Optional[str]:
        """序列化 extra 字段为 JSON 字符串。"""
        return json.dumps(extra) if extra else None

    @staticmethod
    def deserialize_extra(extra: Optional[str]) -> Optional[Dict[str, Any]]:
        """反序列化 extra 字段为字典。"""
        return json.loads(extra) if extra else None

    @staticmethod
    async def create_model_provider(
        payload: ModelProviderIn,
        db: AsyncSession
    ) -> ModelProviderOut:
        """
        创建新的模型连接信息。

        Args:
            payload: 包含模型连接信息的输入数据。
            db: 异步数据库会话。

        Returns:
            创建的模型连接信息。

        Raises:
            HTTPException: 如果输入数据无效或数据库操作失败。
        """
        try:
            obj = ModelProvider(
                name=payload.name,
                base_url=payload.base_url,
                api_key=payload.api_key,
                extra=ModelProviderService.serialize_extra(payload.extra)
            )
            return await create_and_return(db, obj)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"创建模型连接信息失败: {str(e)}"
            )

    @staticmethod
    async def list_model_providers(
        db: AsyncSession
    ) -> List[ModelProviderOut]:
        """
        获取所有模型连接信息列表。

        Args:
            db: 异步数据库会话。

        Returns:
            模型连接信息列表。
        """
        rows = await db.execute(select(ModelProvider))
        return [
            ModelProviderOut(
                **ModelProviderOut.from_orm(r).dict(),
                extra=ModelProviderService.deserialize_extra(r.extra)
            )
            for r in rows.scalars().all()
        ]

    @staticmethod
    async def get_model_provider_by_id(
        pid: int,
        db: AsyncSession
    ) -> ModelProviderOut:
        """
        根据 ID 获取模型连接信息。

        Args:
            pid: 模型连接信息的 ID。
            db: 异步数据库会话。

        Returns:
            匹配的模型连接信息。

        Raises:
            HTTPException: 如果未找到匹配的模型连接信息。
        """
        row = await db.execute(
            select(ModelProvider).filter(ModelProvider.id == pid)
        )
        row = row.scalar_one_or_none()
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的模型连接信息"
            )
        return ModelProviderOut(
            **ModelProviderOut.from_orm(row).dict(),
            extra=ModelProviderService.deserialize_extra(row.extra)
        )

    @staticmethod
    async def update_model_provider(
        pid: int,
        payload: ModelProviderIn,
        db: AsyncSession
    ) -> ModelProviderOut:
        """
        更新模型连接信息。

        Args:
            pid: 模型连接信息的 ID。
            payload: 包含更新数据的输入。
            db: 异步数据库会话。

        Returns:
            更新后的模型连接信息。

        Raises:
            HTTPException: 如果未找到匹配的模型连接信息或更新失败。
        """
        obj = await db.get(ModelProvider, pid)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的模型连接信息"
            )
        try:
            obj.name = payload.name
            obj.base_url = payload.base_url
            obj.api_key = payload.api_key
            obj.extra = ModelProviderService.serialize_extra(payload.extra)
            await db.commit()
            await db.refresh(obj)
            return ModelProviderOut(
                **ModelProviderOut.from_orm(obj).dict(),
                extra=ModelProviderService.deserialize_extra(obj.extra)
            )
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"更新模型连接信息失败: {str(e)}"
            )

    @staticmethod
    async def delete_model_provider(
        pid: int,
        db: AsyncSession
    ) -> None:
        """
        删除模型连接信息。

        Args:
            pid: 模型连接信息的 ID。
            db: 异步数据库会话。

        Raises:
            HTTPException: 如果未找到匹配的模型连接信息或删除失败。
        """
        obj = await db.get(ModelProvider, pid)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的模型连接信息"
            )
        try:
            await db.delete(obj)
            await db.commit()
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"删除模型连接信息失败: {str(e)}"
            )