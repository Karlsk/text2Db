# -----------------------------
# 统一管理：数据集（Dataset）
# -----------------------------
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_schemas import DatasetOut, DatasetIn
from app.services.dataset_service import DatasetService
from app.db.crud import get_db

router = APIRouter(prefix="/datasets", tags=["Datasets"])


@router.post("/create", response_model=DatasetOut, status_code=status.HTTP_201_CREATED)
async def create_dataset(
        payload: DatasetIn,
        db: AsyncSession = Depends(get_db)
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
    return await DatasetService.create_dataset(payload, db)


@router.get("/get_infos", response_model=List[DatasetOut])
async def list_datasets(
        db: AsyncSession = Depends(get_db)
) -> List[DatasetOut]:
    """
    获取所有数据集列表。

    Args:
        db: 异步数据库会话。

    Returns:
        数据集列表。
    """
    return await DatasetService.list_datasets(db)


@router.get("/{did}/get_info", response_model=DatasetOut)
async def get_dataset_by_did(
        did: int,
        db: AsyncSession = Depends(get_db)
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
    return await DatasetService.get_dataset_by_did(did, db)


@router.put("/{did}/update", response_model=DatasetOut)
async def update_dataset(
        did: int,
        payload: DatasetIn,
        db: AsyncSession = Depends(get_db)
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
    return await DatasetService.update_dataset(did, payload, db)


@router.delete("/{did}/delete", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dataset(
        did: int,
        db: AsyncSession = Depends(get_db)
) -> None:
    """
    删除数据集。

    Args:
        did: 数据集的 ID。
        db: 异步数据库会话。

    Raises:
        HTTPException: 如果未找到匹配的数据集或删除失败。
    """
    await DatasetService.delete_dataset(did, db)
