# -----------------------------
# 统一管理：模型连接信息（ModelProvider）
# -----------------------------
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_schemas import ModelProviderOut, ModelProviderIn
from app.services.model_provider_service import ModelProviderService
from app.db.crud import get_db

router = APIRouter(prefix="/model-providers", tags=["ModelProviders"])


@router.post("/create", response_model=ModelProviderOut, status_code=status.HTTP_201_CREATED)
async def create_model_provider(
        payload: ModelProviderIn,
        db: AsyncSession = Depends(get_db)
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
    return await ModelProviderService.create_model_provider(payload, db)


@router.get("/get_infos", response_model=List[ModelProviderOut])
async def list_model_providers(
        db: AsyncSession = Depends(get_db)
) -> List[ModelProviderOut]:
    """
    获取所有模型连接信息列表。

    Args:
        db: 异步数据库会话。

    Returns:
        模型连接信息列表。
    """
    return await ModelProviderService.list_model_providers(db)


@router.get("/{pid}/get_info", response_model=ModelProviderOut)
async def get_model_provider_by_id(
        pid: int,
        db: AsyncSession = Depends(get_db)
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
    return await ModelProviderService.get_model_provider_by_id(pid, db)


@router.put("/{pid}/update", response_model=ModelProviderOut)
async def update_model_provider(
        pid: int,
        payload: ModelProviderIn,
        db: AsyncSession = Depends(get_db)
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
    return await ModelProviderService.update_model_provider(pid, payload, db)


@router.delete("/{pid}/delete", status_code=status.HTTP_204_NO_CONTENT)
async def delete_model_provider(
        pid: int,
        db: AsyncSession = Depends(get_db)
) -> None:
    """
    删除模型连接信息。

    Args:
        pid: 模型连接信息的 ID。
        db: 异步数据库会话。

    Raises:
        HTTPException: 如果未找到匹配的模型连接信息或删除失败。
    """
    await ModelProviderService.delete_model_provider(pid, db)
