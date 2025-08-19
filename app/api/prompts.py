# -----------------------------
# 统一管理：Prompt 模版（PromptTemplate）
# -----------------------------
from typing import List, Optional
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_schemas import PromptTemplateOut, PromptTemplateIn
from app.services.prompt_service import PromptService
from app.db.crud import get_db

router = APIRouter(prefix="/prompt_templates", tags=["PromptTemplates"])


@router.post("/create", response_model=PromptTemplateOut, status_code=status.HTTP_201_CREATED)
async def create_prompt(
        payload: PromptTemplateIn,
        db: AsyncSession = Depends(get_db)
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
    return await PromptService.create_prompt(payload, db)


@router.get("/get_infos", response_model=List[PromptTemplateOut])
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
    return await PromptService.list_prompts(assistant_id, purpose, db)


@router.get("/{pid}/get_info", response_model=PromptTemplateOut)
async def get_prompt_by_pid(
        pid: int,
        db: AsyncSession = Depends(get_db)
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
    return await PromptService.get_prompt_by_pid(pid, db)


@router.put("/{pid}/update", response_model=PromptTemplateOut)
async def update_prompt(
        pid: int,
        payload: PromptTemplateIn,
        db: AsyncSession = Depends(get_db)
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
    return await PromptService.update_prompt(pid, payload, db)


@router.delete("/{pid}/delete", status_code=status.HTTP_204_NO_CONTENT)
async def delete_prompt(
        pid: int,
        db: AsyncSession = Depends(get_db)
) -> None:
    """
    删除 Prompt 模版。

    Args:
        pid: Prompt 模版的 ID。
        db: 异步数据库会话。

    Raises:
        HTTPException: 如果未找到匹配的 Prompt 模版或删除失败。
    """
    await PromptService.delete_prompt(pid, db)
