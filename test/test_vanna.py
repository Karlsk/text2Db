from vanna.openai.openai_chat import OpenAI_Chat
from vanna.chromadb.chromadb_vector import ChromaDB_VectorStore
import openai
import json, re
import os, sys, unittest
from chromadb.utils import embedding_functions

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.db.connectors import get_connector


class EmbeddingFunctionFactory:
    @staticmethod
    def create_embedding_function(embedding_type, **kwargs):
        """
        根据类型创建不同的 embedding_fn
        :param embedding_type: 嵌入类型，例如 "openai", "bge-m3"
        :param kwargs: 其他参数，如 model_name, api_key, api_base 等
        :return: 对应的 embedding_fn
        """
        if embedding_type == "openai":
            return embedding_functions.OpenAIEmbeddingFunction(
                model_name=kwargs.get("model_name"),
                api_key=kwargs.get("api_key"),
                api_base=kwargs.get("api_base")
            )
        elif embedding_type == "bge-m3":
            return embedding_functions.OpenAIEmbeddingFunction(
                model_name="BAAI/bge-m3",
                api_key=kwargs.get("api_key"),
                api_base=kwargs.get("api_base")
            )
        else:
            raise ValueError(f"Unsupported embedding type: {embedding_type}")

class MyVanna(ChromaDB_VectorStore, OpenAI_Chat):
    def __init__(self, config=None, chat_llm=None):
        ChromaDB_VectorStore.__init__(self, config=config)
        OpenAI_Chat.__init__(self, client=chat_llm, config={"dialect": "influxdb1.8.0"})

class TestVanna(unittest.TestCase):
    openai_embedding_fn = EmbeddingFunctionFactory.create_embedding_function(
        embedding_type="openai",
        model_name="BAAI/bge-m3",
        api_key="sk-thdrgehcancftcturkzilhonpxzlxisagnlqdvfmhrkbhzuk",
        api_base="https://api.siliconflow.cn/v1"
    )

    chat_llm = openai.Client(
        api_key='sk-thdrgehcancftcturkzilhonpxzlxisagnlqdvfmhrkbhzuk',
        base_url="https://api.siliconflow.cn/v1",
    )

    vn = MyVanna(config={
        'embedding_function': openai_embedding_fn,
        "n_results_ddl": 5,
        "path": "vector_db/"
    })

    db_config = {
        "host": '172.17.1.222',  # 主机名(或IP地址)
        "port": 3306,  # 端口，默认3306
        "user": 'root',  # 账户名
        "password": '1234',  # 密码
        "database": "terra_analyics"  # 设置自动提交
    }

    def test_db_connect(self):
        connector = get_connector("mysql", self.db_config)
        tables = connector.get_use_tables()
        print(tables)

        ddl_list = []
        for table in tables:
            ddl_list.append(connector.get_table_ddl(table))
        print(ddl_list)

        self.vn.train()

