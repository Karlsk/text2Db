# -----------------------------
# 统一管理：FewShot（FewShotExample）
# -----------------------------
from typing import List, Optional
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_schemas import FewShotOut, FewShotIn
from app.services.fewshot_service import FewShotService
from app.db.crud import get_db

router = APIRouter(prefix="/fewshots", tags=["Fewshots"])


@router.post("/create", response_model=FewShotOut, status_code=status.HTTP_201_CREATED)
async def create_fewshot(
        payload: FewShotIn,
        db: AsyncSession = Depends(get_db)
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
    return await FewShotService.create_fewshot(payload, db)


@router.get("/get_infos", response_model=List[FewShotOut])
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
    return await FewShotService.list_fewshots(dataset_id, db)


@router.get("/{fid}/get_info", response_model=FewShotOut)
async def get_fewshot_by_fid(
        fid: int,
        db: AsyncSession = Depends(get_db)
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
    return await FewShotService.get_fewshot_by_fid(fid, db)


@router.delete("/{fid}/delete", status_code=status.HTTP_204_NO_CONTENT)
async def delete_fewshot(
        fid: int,
        db: AsyncSession = Depends(get_db)
) -> None:
    """
    删除 FewShot 示例。

    Args:
        fid: FewShot 示例的 ID。
        db: 异步数据库会话。

    Raises:
        HTTPException: 如果未找到匹配的 FewShot 示例或删除失败。
    """
    await FewShotService.delete_fewshot(fid, db)
