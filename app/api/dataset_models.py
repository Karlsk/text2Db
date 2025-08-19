# -----------------------------
# 统一管理：数据模型（DatasetModel）
# -----------------------------
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models.api_schemas import DbModelOut, DbModelIn
from app.db.crud import get_db
from app.services.dataset_model_service import DatasetModelService

router = APIRouter(prefix="/dataset_models", tags=["Datasets"])


@router.post("/create", response_model=DbModelOut)
async def create_db_model(payload: DbModelIn, db: Session = Depends(get_db)):
    return await DatasetModelService.create_db_model(payload, db)


@router.get("/get_infos", response_model=List[DbModelOut])
async def list_db_models(dataset_id: Optional[int] = None, db: Session = Depends(get_db)):
    return await DatasetModelService.list_db_models(dataset_id, db)


@router.get("/{mid}/get_info", response_model=DbModelOut)
async def get_db_model_by_mid(mid: int, db: Session = Depends(get_db)):
    return await DatasetModelService.get_db_model_by_mid(mid, db)


@router.put("/{mid}/update", response_model=DbModelOut)
async def update_db_model(mid: int, payload: DbModelIn, db: Session = Depends(get_db)):
    return await DatasetModelService.update_db_model(mid, payload, db)


@router.delete("/{mid}/delete")
async def delete_db_model(mid: int, db: Session = Depends(get_db)):
    return await DatasetModelService.delete_db_model(mid, db)
