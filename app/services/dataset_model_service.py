# -----------------------------
# DatasetModelService: 数据模型服务
# -----------------------------
import json
from typing import List, Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.api_schemas import DbModelOut, DbModelIn
from app.models.dataset import DatasetModel, Dataset


class DatasetModelService:
    @staticmethod
    async def create_db_model(payload: DbModelIn, db: Session) -> DbModelOut:
        if not db.query(Dataset).get(payload.dataset_id):
            raise HTTPException(400, "dataset_id not exist")
        obj = DatasetModel(
            dataset_id=payload.dataset_id,
            name=payload.name,
            ddl=payload.ddl,
            json_schema=json.dumps(payload.json_schema) if payload.json_schema else None
        )
        db.add(obj)
        db.commit()
        db.refresh(obj)
        data = DbModelOut.from_orm(obj).dict()
        data["json_schema"] = json.loads(obj.json_schema) if obj.json_schema else None
        return DbModelOut(**data)

    @staticmethod
    async def list_db_models(dataset_id: Optional[int], db: Session) -> List[DbModelOut]:
        q = db.query(DatasetModel)
        if dataset_id:
            q = q.filter(DatasetModel.dataset_id == dataset_id)
        rows = q.all()
        out = []
        for r in rows:
            data = DbModelOut.from_orm(r).dict()
            data["json_schema"] = json.loads(r.json_schema) if r.json_schema else None
            out.append(DbModelOut(**data))
        return out

    @staticmethod
    async def get_db_model_by_mid(mid: int, db: Session) -> DbModelOut:
        row = db.query(DatasetModel).filter(DatasetModel.id == mid).first()
        if not row:
            raise HTTPException(status_code=404, detail="DbModel not found")
        data = DbModelOut.from_orm(row).dict()
        data["json_schema"] = json.loads(row.json_schema) if row.json_schema else None
        return DbModelOut(**data)

    @staticmethod
    async def update_db_model(mid: int, payload: DbModelIn, db: Session) -> DbModelOut:
        obj = db.query(DatasetModel).get(mid)
        if not obj:
            raise HTTPException(404, "DbModel not found")
        obj.dataset_id = payload.dataset_id
        obj.name = payload.name
        obj.ddl = payload.ddl
        obj.json_schema = json.dumps(payload.json_schema) if payload.json_schema else None
        db.commit()
        db.refresh(obj)
        data = DbModelOut.from_orm(obj).dict()
        data["json_schema"] = json.loads(obj.json_schema) if obj.json_schema else None
        return DbModelOut(**data)

    @staticmethod
    async def delete_db_model(mid: int, db: Session) -> dict:
        obj = db.query(DatasetModel).get(mid)
        if not obj:
            raise HTTPException(404, "DbModel not found")
        db.delete(obj)
        db.commit()
        return {"ok": True}