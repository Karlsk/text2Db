# -----------------------------
# Pydantic 模型（入参/出参）
# -----------------------------
from __future__ import annotations


from typing import Optional

from pydantic import BaseModel, Field


class ModelProviderIn(BaseModel):
    name: str
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    extra: Optional[dict] = None


class ModelProviderOut(ModelProviderIn):
    id: int

    class Config:
        orm_mode = True


class DbConnectionIn(BaseModel):
    name: str
    driver: str = "mysql+pymysql"
    host: str
    port: int = 3306
    username: str
    password: str
    database: str
    params: Optional[str] = None


class DbConnectionOut(DbConnectionIn):
    id: int
    sqlalchemy_url: str

    class Config:
        orm_mode = True


class DatasetIn(BaseModel):
    name: str
    description: Optional[str] = None
    db_connection_id: int


class DatasetOut(DatasetIn):
    id: int

    class Config:
        orm_mode = True


class DbModelIn(BaseModel):
    dataset_id: int
    name: str
    ddl: Optional[str] = None
    json_schema: Optional[dict] = None


class DbModelOut(DbModelIn):
    id: int

    class Config:
        orm_mode = True


class GlossaryTermIn(BaseModel):
    dataset_id: int
    term: str
    definition: str


class GlossaryTermOut(GlossaryTermIn):
    id: int

    class Config:
        orm_mode = True


class FewShotIn(BaseModel):
    dataset_id: int
    user_question: str
    target_sql: str
    notes: Optional[str] = None


class FewShotOut(FewShotIn):
    id: int

    class Config:
        orm_mode = True


class PromptTemplateIn(BaseModel):
    assistant_id: int
    name: str
    purpose: str = "nl2sql"
    content: str


class PromptTemplateOut(PromptTemplateIn):
    id: int

    class Config:
        orm_mode = True


class AssistantIn(BaseModel):
    name: str
    dataset_id: int
    model_provider_id: Optional[int] = None
    model_name: Optional[str] = None


class AssistantOut(AssistantIn):
    id: int

    class Config:
        orm_mode = True


class NL2SQLRequest(BaseModel):
    question: str
    topn_schema: int = Field(5, ge=0, le=50)


class NL2SQLResponse(BaseModel):
    sql: str
    notice: Optional[str] = None
