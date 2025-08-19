# -----------------------------
# 统一管理：助手（Assistant）
# -----------------------------
import json
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_schemas import AssistantOut, AssistantIn, NL2SQLResponse, NL2SQLRequest
from app.models.assistant import Assistant
from app.services.assistant_service import AssistantService
from app.db.crud import get_db

router = APIRouter(prefix="/assistants", tags=["Assistants"])

DEFAULT_NL2SQL_TEMPLATE = (
    "#Role: You are a data analyst experienced in SQL.\n"
    "#Task: Convert the user Question to a SQL query that can run on the target database.\n"
    "#Rules:\n"
    "1. ONLY use columns and values mentioned in the Schema.\n"
    "2. ALWAYS specify time range if the question implies time.\n"
    "3. DO NOT hallucinate tables or columns.\n"
    "4. Return ONLY the SQL without explanations.\n"
)


def _try_llm_nl2sql(assistant: Assistant, prompt: str) -> tuple[str, str]:
    """尝试调用 LLM 进行 NL2SQL 转换。"""
    pass


@router.post("/create", response_model=AssistantOut, status_code=status.HTTP_201_CREATED)
async def create_assistant(
        payload: AssistantIn,
        db: AsyncSession = Depends(get_db)
) -> AssistantOut:
    """
    创建新的助手。

    Args:
        payload: 包含助手信息的输入数据。
        db: 异步数据库会话。

    Returns:
        创建的助手信息。

    Raises:
        HTTPException: 如果输入数据无效或数据库操作失败。
    """
    return await AssistantService.create_assistant(payload, db)


@router.get("/get_infos", response_model=List[AssistantOut])
async def list_assistants(
        db: AsyncSession = Depends(get_db)
) -> List[AssistantOut]:
    """
    获取所有助手列表。

    Args:
        db: 异步数据库会话。

    Returns:
        助手列表。
    """
    return await AssistantService.list_assistants(db)


@router.get("/{aid}/get_info", response_model=AssistantOut)
async def get_assistant_by_aid(
        aid: int,
        db: AsyncSession = Depends(get_db)
) -> AssistantOut:
    """
    根据 ID 获取助手信息。

    Args:
        aid: 助手的 ID。
        db: 异步数据库会话。

    Returns:
        匹配的助手信息。

    Raises:
        HTTPException: 如果未找到匹配的助手。
    """
    return await AssistantService.get_assistant_by_aid(aid, db)


@router.put("/{aid}/update", response_model=AssistantOut)
async def update_assistant(
        aid: int,
        payload: AssistantIn,
        db: AsyncSession = Depends(get_db)
) -> AssistantOut:
    """
    更新助手信息。

    Args:
        aid: 助手的 ID。
        payload: 包含更新数据的输入。
        db: 异步数据库会话。

    Returns:
        更新后的助手信息。

    Raises:
        HTTPException: 如果未找到匹配的助手或更新失败。
    """
    return await AssistantService.update_assistant(aid, payload, db)


@router.delete("/{aid}/delete", status_code=status.HTTP_204_NO_CONTENT)
async def delete_assistant(
        aid: int,
        db: AsyncSession = Depends(get_db)
) -> None:
    """
    删除助手。

    Args:
        aid: 助手的 ID。
        db: 异步数据库会话。

    Raises:
        HTTPException: 如果未找到匹配的助手或删除失败。
    """
    await AssistantService.delete_assistant(aid, db)


@router.post("/{assistant_id}/nl2sql", response_model=NL2SQLResponse)
async def nl2sql(
        assistant_id: int,
        payload: NL2SQLRequest,
        db: AsyncSession = Depends(get_db)
) -> NL2SQLResponse:
    """
    将自然语言转换为 SQL 查询。

    Args:
        assistant_id: 助手的 ID。
        payload: 包含自然语言问题的输入数据。
        db: 异步数据库会话。

    Returns:
        转换后的 SQL 查询和提示信息。

    Raises:
        HTTPException: 如果未找到匹配的助手或转换失败。
    """
    return await AssistantService.nl2sql(assistant_id, payload, db)
