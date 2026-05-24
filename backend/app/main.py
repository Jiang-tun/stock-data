# -*- coding: utf-8 -*-
# @Time    : 2026/4/7 17:42
# @Author  : 江个豚
import os
import sys

# 确保当前目录在路径中
if __name__ == "__main__":
    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if backend_dir not in sys.path:
        sys.path.insert(0, backend_dir)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import stock, ai, scheduler_api, sentiment_api, user_api, dashboard_api, analysis_api
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="股票数据采集+AI分析系统 API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stock.router)
app.include_router(ai.router)
app.include_router(scheduler_api.router)
app.include_router(sentiment_api.router)
app.include_router(user_api.router)
app.include_router(dashboard_api.router)
app.include_router(analysis_api.router)


@app.get("/")
def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app="app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
