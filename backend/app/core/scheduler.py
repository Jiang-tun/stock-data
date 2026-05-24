# -*- coding: utf-8 -*-
"""定时任务调度器"""

import os
import sys
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import logging

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.services.stock_crawler import get_stock_data
from app.core.config import settings
from app.core.database import SessionLocal
from app.core.models import SchedulerConfig

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def load_config_from_db():
    """从数据库加载配置"""
    db = SessionLocal()
    try:
        config = db.query(SchedulerConfig).first()
        if config:
            return {
                "enabled": bool(config.enabled),
                "type": config.stock_type,
                "pages": config.pages,
                "hour": config.hour,
                "minute": config.minute,
                "interval_hours": config.interval_hours
            }
        else:
            default_config = {
                "enabled": False,
                "type": "all",
                "pages": 1,
                "hour": 9,
                "minute": 30,
                "interval_hours": 2
            }
            new_config = SchedulerConfig(
                enabled=0,
                stock_type="all",
                pages=1,
                hour=9,
                minute=30,
                interval_hours=2
            )
            db.add(new_config)
            db.commit()
            return default_config
    except Exception as e:
        logger.error(f"加载配置失败: {e}")
        return {
            "enabled": False,
            "type": "all",
            "pages": 1,
            "hour": 9,
            "minute": 30,
            "interval_hours": 2
        }
    finally:
        db.close()


def save_config_to_db(config: dict):
    """保存配置到数据库"""
    db = SessionLocal()
    try:
        db_config = db.query(SchedulerConfig).first()
        if db_config:
            db_config.enabled = 1 if config["enabled"] else 0
            db_config.stock_type = config["type"]
            db_config.pages = config["pages"]
            db_config.hour = config["hour"]
            db_config.minute = config["minute"]
            db_config.interval_hours = config["interval_hours"]
        else:
            db_config = SchedulerConfig(
                enabled=1 if config["enabled"] else 0,
                stock_type=config["type"],
                pages=config["pages"],
                hour=config["hour"],
                minute=config["minute"],
                interval_hours=config["interval_hours"]
            )
            db.add(db_config)
        db.commit()
        logger.info("配置已保存到数据库")
    except Exception as e:
        db.rollback()
        logger.error(f"保存配置失败: {e}")
    finally:
        db.close()


job_config = load_config_from_db()

def run_stock_collection():
    """执行股票数据采集任务"""
    try:
        logger.info(f"[{datetime.now()}] 开始执行定时采集任务...")
        result = get_stock_data(stock_type=job_config["type"], page=job_config["pages"])
        if "error" in result:
            logger.error(f"采集失败: {result['error']}")
        else:
            logger.info(f"采集完成，共获取 {len(result.get('list', []))} 条数据")
    except Exception as e:
        logger.error(f"采集任务异常: {str(e)}")


def start_scheduler():
    """启动调度器"""
    if not scheduler.running:
        scheduler.start()
        logger.info("调度器已启动")


def stop_scheduler():
    """停止调度器"""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("调度器已停止")


def update_job_config(config: dict):
    """更新任务配置并重新调度"""
    global job_config

    job_config = config
    save_config_to_db(config)

    existing_job = scheduler.get_job("stock_collection")

    if existing_job:
        scheduler.remove_job("stock_collection")

    if job_config["enabled"]:
        trigger = CronTrigger(
            hour=job_config["hour"],
            minute=job_config["minute"]
        )
        scheduler.add_job(
            run_stock_collection,
            trigger=trigger,
            id="stock_collection",
            name="股票数据定时采集",
            replace_existing=True
        )
        logger.info(f"定时任务已更新: 每天 {job_config['hour']:02d}:{job_config['minute']:02d} 执行")
    else:
        logger.info("定时任务已禁用")

    return {
        "enabled": job_config["enabled"],
        "type": job_config["type"],
        "pages": job_config["pages"],
        "hour": job_config["hour"],
        "minute": job_config["minute"],
        "interval_hours": job_config["interval_hours"]
    }


def get_job_status():
    """获取任务状态"""
    job = scheduler.get_job("stock_collection")
    return {
        "running": scheduler.running,
        "job_exists": job is not None,
        "next_run_time": job.next_run_time.isoformat() if job and job.next_run_time else None,
        "config": {
            "enabled": job_config["enabled"],
            "type": job_config["type"],
            "pages": job_config["pages"],
            "hour": job_config["hour"],
            "minute": job_config["minute"],
            "interval_hours": job_config["interval_hours"]
        }
    }
