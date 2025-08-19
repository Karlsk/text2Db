import yaml
from pathlib import Path
from typing import Dict, Any


class Config:
    """配置管理类"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self) -> None:
        """加载配置文件"""
        config_path = Path(__file__).parent.parent.parent / "etc" / "config.yml"
        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)

    @property
    def db_config(self) -> Dict[str, Any]:
        """获取数据库配置"""
        return self._config['database']

    @property
    def db_type(self) -> str:
        """获取数据库类型"""
        return self._config['database']['type']


# 全局配置实例
settings = Config()
