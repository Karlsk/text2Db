# -----------------------------
# 统一管理：数据库连接信息（DbConnection）
# -----------------------------
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_schemas import DbConnectionOut, DbConnectionIn
from app.db.crud import get_db
from app.services.db_connection_service import DbConnectionService

router = APIRouter(prefix="/db-connections", tags=["DbConnections"])


@router.post("/create", response_model=DbConnectionOut, status_code=status.HTTP_201_CREATED)
async def create_db_connection(
        payload: DbConnectionIn,
        db: AsyncSession = Depends(get_db)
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
    return await DbConnectionService.create_db_connection(payload, db)


@router.get("/get_infos", response_model=List[DbConnectionOut])
async def list_db_connections(
        db: AsyncSession = Depends(get_db)
) -> List[DbConnectionOut]:
    """
    获取所有数据库连接信息列表。

    Args:
        db: 异步数据库会话。

    Returns:
        数据库连接信息列表。
    """
    return await DbConnectionService.list_db_connections(db)


@router.get("/{pid}/get_info", response_model=DbConnectionOut)
async def get_db_connection_by_pid(
        pid: int,
        db: AsyncSession = Depends(get_db)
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
    return await DbConnectionService.get_db_connection_by_pid(pid, db)


@router.put("/{cid}/update", response_model=DbConnectionOut)
async def update_db_connection(
        cid: int,
        payload: DbConnectionIn,
        db: AsyncSession = Depends(get_db)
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
    return await DbConnectionService.update_db_connection(cid, payload, db)


@router.delete("/{cid}/delete", status_code=status.HTTP_204_NO_CONTENT)
async def delete_db_connection(
        cid: int,
        db: AsyncSession = Depends(get_db)
) -> None:
    """
    删除数据库连接信息。

    Args:
        cid: 数据库连接信息的 ID。
        db: 异步数据库会话。

    Raises:
        HTTPException: 如果未找到匹配的数据库连接信息或删除失败。
    """
    await DbConnectionService.delete_db_connection(cid, db)
