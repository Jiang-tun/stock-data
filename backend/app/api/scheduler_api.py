# -*- coding: utf-8 -*-
"""定时任务API"""

from fastapi import APIRouter
from pydantic import BaseModel
from app.core.scheduler import (
    update_job_config,
    get_job_status,
    start_scheduler,
    stop_scheduler,
    run_stock_collection
)

router = APIRouter(prefix="/api/scheduler", tags=["scheduler"])


class SchedulerConfig(BaseModel):
    enabled: bool
    type: str = "all"
    pages: int = 1
    hour: int = 9
    minute: int = 30
    interval_hours: int = 2


@router.get("/status")
def get_scheduler_status():
    """获取定时任务状态"""
    try:
        status = get_job_status()
        return {
            "code": 200,
            "msg": "success",
            "data": status
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": "获取状态失败",
            "error": str(e)
        }


@router.post("/config")
def set_scheduler_config(config: SchedulerConfig):
    """配置定时任务"""
    try:
        start_scheduler()

        config_dict = {
            "enabled": config.enabled,
            "type": config.type,
            "pages": config.pages,
            "hour": config.hour,
            "minute": config.minute,
            "interval_hours": config.interval_hours
        }

        result = update_job_config(config_dict)

        return {
            "code": 200,
            "msg": "配置成功" if config.enabled else "定时任务已禁用",
            "data": result
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": "配置失败",
            "error": str(e)
        }


@router.post("/start")
def start_scheduler_api():
    """手动启动调度器"""
    try:
        start_scheduler()
        return {
            "code": 200,
            "msg": "调度器已启动"
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": "启动失败",
            "error": str(e)
        }


@router.post("/stop")
def stop_scheduler_api():
    """手动停止调度器"""
    try:
        stop_scheduler()
        return {
            "code": 200,
            "msg": "调度器已停止"
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": "停止失败",
            "error": str(e)
        }


@router.post("/run")
def run_collection_now():
    """立即执行一次采集任务"""
    try:
        run_stock_collection()
        return {
            "code": 200,
            "msg": "采集任务已开始，请查看日志"
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": "执行失败",
            "error": str(e)
        }
