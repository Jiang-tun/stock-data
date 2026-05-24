# -*- coding: utf-8 -*-
# @Time    : 2026/4/11
# @Author  : 江个豚
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    # 尝试多个位置的 .env 文件
    env_paths = [
        Path(__file__).parent.parent.parent / ".env",
        Path(__file__).parent.parent / ".env",
        Path(__file__).parent / ".env",
        Path.cwd() / ".env"
    ]
    for env_path in env_paths:
        if env_path.exists():
            load_dotenv(env_path)
            break
except ImportError:
    pass

class Settings:
    PROJECT_NAME = "股票数据采集+AI分析系统"
    VERSION = "1.0.0"

    # API 配置
    API_HOST = os.getenv("API_HOST", "127.0.0.1")
    API_PORT = int(os.getenv("API_PORT", "8000"))

    # MySQL 配置
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "root")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "stock_data")

    # Ollama 配置
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma2:9b")

    # Cookie JS 路径
    COOKIE_JS_PATH = str(Path(__file__).parent.parent.parent / "tools" / "get_cookie.js")


settings = Settings()
