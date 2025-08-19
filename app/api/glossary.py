# -----------------------------
# 统一管理：术语（GlossaryTerm）
# -----------------------------
from typing import List, Optional
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_schemas import GlossaryTermOut, GlossaryTermIn
from app.services.glossary_service import GlossaryService
from app.db.crud import get_db

router = APIRouter(prefix="/glossary", tags=["Glossary"])


@router.post("/create", response_model=GlossaryTermOut, status_code=status.HTTP_201_CREATED)
async def create_glossary(
        payload: GlossaryTermIn,
        db: AsyncSession = Depends(get_db)
) -> GlossaryTermOut:
    """
    创建新的术语
    
    Args:
        payload: 包含术语信息的输入数据
        db: 异步数据库会话
        
    Returns:
        创建的术语信息
        
    Raises:
        HTTPException: 400 - 如果数据集ID不存在
        HTTPException: 500 - 如果创建过程中发生错误
    """
    return await GlossaryService.create_glossary(payload, db)


@router.get("/get_infos", response_model=List[GlossaryTermOut])
async def list_glossary(
        dataset_id: Optional[int] = None,
        db: AsyncSession = Depends(get_db)
) -> List[GlossaryTermOut]:
    """
    获取术语列表
    
    Args:
        dataset_id: 可选的数据集ID，用于筛选
        db: 异步数据库会话
        
    Returns:
        术语列表
    """
    return await GlossaryService.list_glossary(dataset_id, db)


@router.get("/{gid}/get_info", response_model=GlossaryTermOut)
async def get_glossary_by_gid(
        gid: int,
        db: AsyncSession = Depends(get_db)
) -> GlossaryTermOut:
    """
    根据ID获取术语详情
    
    Args:
        gid: 术语ID
        db: 异步数据库会话
        
    Returns:
        术语详情
        
    Raises:
        HTTPException: 404 - 如果术语不存在
    """
    return await GlossaryService.get_glossary_by_gid(gid, db)


@router.put("/{gid}/update", response_model=GlossaryTermOut)
async def update_glossary(
        gid: int,
        payload: GlossaryTermIn,
        db: AsyncSession = Depends(get_db)
) -> GlossaryTermOut:
    """
    更新术语信息
    
    Args:
        gid: 术语ID
        payload: 包含更新数据的输入
        db: 异步数据库会话
        
    Returns:
        更新后的术语信息
        
    Raises:
        HTTPException: 404 - 如果术语不存在
        HTTPException: 400 - 如果数据集ID不存在
        HTTPException: 500 - 如果更新过程中发生错误
    """
    return await GlossaryService.update_glossary(gid, payload, db)


@router.delete("/{gid}/delete", status_code=status.HTTP_204_NO_CONTENT)
async def delete_glossary(
        gid: int,
        db: AsyncSession = Depends(get_db)
) -> None:
    """
    删除术语
    
    Args:
        gid: 术语ID
        db: 异步数据库会话
        
    Raises:
        HTTPException: 404 - 如果术语不存在
        HTTPException: 500 - 如果删除过程中发生错误
    """
    await GlossaryService.delete_glossary(gid, db)
