from typing import Any, Dict
from .database import DatabaseInterface
from .mysql_adapter import MySQLAdapter
from .postgresql_adapter import PostgreSQLAdapter


class DatabaseFactory:
    """数据库工厂类"""

    @staticmethod
    def create(db_type: str) -> DatabaseInterface:
        """
        创建数据库实例
        
        Args:
            db_type: 数据库类型 (mysql/postgresql)
            
        Returns:
            数据库适配器实例
            
        Raises:
            ValueError: 当不支持的数据库类型时抛出
        """
        adapters = {
            'mysql': MySQLAdapter,
            'postgresql': PostgreSQLAdapter
        }

        if db_type not in adapters:
            raise ValueError(f"不支持的数据库类型: {db_type}")

        return adapters[db_type]()
