# -----------------------------
# 助手服务模块（AssistantService）
# -----------------------------
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import json

from app.models.api_schemas import AssistantOut, AssistantIn, NL2SQLResponse, NL2SQLRequest
from app.models.llm_provider import ModelProvider
from app.models.assistant import Assistant
from app.models.prompt_template import PromptTemplate
from app.models.dataset import Dataset, DatasetModel, GlossaryTerm, FewShotExample
from app.models.query_log import QueryLog
from app.db.crud import get_db, create_and_return

DEFAULT_NL2SQL_TEMPLATE = (
    "#Role: You are a data analyst experienced in SQL.\n"
    "#Task: Convert the user Question to a SQL query that can run on the target database.\n"
    "#Rules:\n"
    "1. ONLY use columns and values mentioned in the Schema.\n"
    "2. ALWAYS specify time range if the question implies time.\n"
    "3. DO NOT hallucinate tables or columns.\n"
    "4. Return ONLY the SQL without explanations.\n"
)

class AssistantService:
    """
    助手服务类，封装与助手相关的业务逻辑。
    """

    @staticmethod
    async def create_assistant(
        payload: AssistantIn,
        db: AsyncSession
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
        try:
            dataset = await db.get(Dataset, payload.dataset_id)
            if not dataset:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="dataset_id not exist"
                )
            if payload.model_provider_id:
                model_provider = await db.get(ModelProvider, payload.model_provider_id)
                if not model_provider:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="model_provider_id not exist"
                    )
            obj = Assistant(**payload.dict())
            return await create_and_return(db, obj)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"创建助手失败: {str(e)}"
            )

    @staticmethod
    async def list_assistants(
        db: AsyncSession
    ) -> List[AssistantOut]:
        """
        获取所有助手列表。

        Args:
            db: 异步数据库会话。

        Returns:
            助手列表。
        """
        result = await db.execute(select(Assistant))
        rows = result.scalars().all()
        return [AssistantOut.from_orm(r) for r in rows]

    @staticmethod
    async def get_assistant_by_aid(
        aid: int,
        db: AsyncSession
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
        result = await db.execute(
            select(Assistant).filter(Assistant.id == aid)
        )
        row = result.scalar_one_or_none()
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的助手"
            )
        return AssistantOut.from_orm(row)

    @staticmethod
    async def update_assistant(
        aid: int,
        payload: AssistantIn,
        db: AsyncSession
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
        obj = await db.get(Assistant, aid)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的助手"
            )
        try:
            dataset = await db.get(Dataset, payload.dataset_id)
            if not dataset:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="dataset_id not exist"
                )
            if payload.model_provider_id:
                model_provider = await db.get(ModelProvider, payload.model_provider_id)
                if not model_provider:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="model_provider_id not exist"
                    )
            for k, v in payload.dict().items():
                setattr(obj, k, v)
            await db.commit()
            await db.refresh(obj)
            return AssistantOut.from_orm(obj)
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"更新助手失败: {str(e)}"
            )

    @staticmethod
    async def delete_assistant(
        aid: int,
        db: AsyncSession
    ) -> None:
        """
        删除助手。

        Args:
            aid: 助手的 ID。
            db: 异步数据库会话。

        Raises:
            HTTPException: 如果未找到匹配的助手或删除失败。
        """
        obj = await db.get(Assistant, aid)
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的助手"
            )
        try:
            await db.delete(obj)
            await db.commit()
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"删除助手失败: {str(e)}"
            )

    @staticmethod
    async def nl2sql(
        assistant_id: int,
        payload: NL2SQLRequest,
        db: AsyncSession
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
        assistant = await db.get(Assistant, assistant_id)
        if not assistant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="未找到匹配的助手"
            )

        dataset = await db.get(Dataset, assistant.dataset_id)
        if not dataset:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="未找到匹配的数据集"
            )

        # 收集 schema 片段（TopN）
        result = await db.execute(
            select(DatasetModel)
            .filter(DatasetModel.dataset_id == dataset.id)
            .order_by(DatasetModel.updated_at.desc())
            .limit(payload.topn_schema)
        )
        models = result.scalars().all()
        schema_snippets = []
        for m in models:
            if m.ddl:
                schema_snippets.append(m.ddl)
            elif m.json_schema:
                schema_snippets.append(json.dumps(json.loads(m.json_schema), ensure_ascii=False))
        schema_text = "\n\n".join(schema_snippets) if schema_snippets else "(no schema registered)"

        # 术语表
        result = await db.execute(
            select(GlossaryTerm)
            .filter(GlossaryTerm.dataset_id == dataset.id)
        )
        glossary = result.scalars().all()
        glossary_text = "\n".join([f"- {g.term}: {g.definition}" for g in glossary]) if glossary else ""

        # fewshots
        result = await db.execute(
            select(FewShotExample)
            .filter(FewShotExample.dataset_id == dataset.id)
        )
        fewshots = result.scalars().all()
        fewshot_text = "\n\n".join([f"Q: {f.user_question}\nSQL: {f.target_sql}" for f in fewshots]) if fewshots else ""

        # 找 NL2SQL 模版
        result = await db.execute(
            select(PromptTemplate)
            .filter(
                PromptTemplate.assistant_id == assistant.id,
                PromptTemplate.purpose == "nl2sql"
            )
            .order_by(PromptTemplate.updated_at.desc())
        )
        nl2sql_tpl = result.scalars().first()
        template = nl2sql_tpl.content if nl2sql_tpl else DEFAULT_NL2SQL_TEMPLATE

        prompt = f"""
{template}

#Schema:
{schema_text}

#Glossary:
{glossary_text}

#FewShots:
{fewshot_text}

#Question:
{payload.question}
"""

        # 优先真实模型调用（OpenAI 兼容），否则退化到占位实现
        sql_text, notice = _try_llm_nl2sql(assistant, prompt)
        if not sql_text:
            # 占位实现：极简规则 —— 若问题包含 "近7天" 等关键词给出模板 SQL
            base_sql = "SELECT * FROM some_table LIMIT 50;"  # 保证永远有返回
            if "近7天" in payload.question or "last 7 days" in payload.question.lower():
                base_sql = "SELECT * FROM orders WHERE order_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY);"
            elif "top" in payload.question.lower():
                base_sql = "SELECT col, COUNT(*) AS cnt FROM some_table GROUP BY col ORDER BY cnt DESC LIMIT 10;"
            sql_text = base_sql
            notice = "LLM 未配置或调用失败，已返回占位 SQL；请在 /model-providers 绑定真实模型以启用 NL2SQL。"

        # 记录日志
        qlog = QueryLog(
            assistant_id=assistant.id,
            question=payload.question,
            generated_sql=sql_text,
            notes=notice
        )
        db.add(qlog)
        await db.commit()

        return NL2SQLResponse(sql=sql_text, notice=notice)


def _try_llm_nl2sql(assistant: Assistant, prompt: str) -> tuple[str, str]:
    """尝试调用 LLM 进行 NL2SQL 转换。"""
    pass