# -*- coding: utf-8 -*-
# @Time    : 2026/4/7 17:42
# @Author  : 江个豚
from fastapi import APIRouter
from app.services.stock_crawler import get_stock_data
from app.services.analysis import zdf, cje, xj, syl, single_trend
from app.core.database import SessionLocal
from app.core.models import StockZdf, StockCje, StockXj, StockSyl, StockSingleTrend, StockList
from pydantic import BaseModel
import json

router = APIRouter(prefix="/api", tags=["stock"])


class ChatRequest(BaseModel):
    question: str


@router.get("/stock")
def api_stock(type: str = "all", page: int = 1):
    """
    获取股票数据接口
    :param type: 股票类型 all / hs / cyb / kcb 等
    :param page: 页码 1,2,3...
    """
    db = SessionLocal()
    try:
        db_records = db.query(StockList).filter(
            StockList.stock_type == type,
            StockList.page_num == page
        ).order_by(StockList.sort_order).all()

        if db_records:
            stock_list = [
                {
                    "gpdm": record.gpdm,
                    "gpmc": record.gpmc,
                    "xj": record.xj,
                    "zdf": record.zdf,
                    "zd": record.zd,
                    "zs": record.zs,
                    "hs": record.hs,
                    "lb": record.lb,
                    "zf": record.zf,
                    "cje": record.cje,
                    "ltg": record.ltg,
                    "ltsz": record.ltsz,
                    "syl": record.syl
                }
                for record in db_records
            ]
            result = {
                "list": stock_list,
                "total_page": page
            }
        else:
            result = get_stock_data(stock_type=type, page=page)

        if "error" in result:
            return {
                "code": 500,
                "msg": "获取数据失败",
                "error": result["error"]
            }

        return {
            "code": 200,
            "msg": "success",
            "data": {
                "length": len(result["list"]),
                "total_page": result["total_page"],
                "type": type,
                "list": result["list"]
            }
        }
    finally:
        db.close()


@router.get("/zdf")
def get_zdf_data():
    db = SessionLocal()
    try:
        db_record = db.query(StockZdf).first()
        if db_record:
            result = json.loads(db_record.raw_data)
        else:
            result = zdf()

        if "error" in result:
            return {
                "code": 500,
                "msg": "获取数据失败",
                "error": result["error"]
            }

        return {
            "code": 200,
            "msg": "success",
            "data": {
                "list": result
            }
        }
    finally:
        db.close()


@router.get("/cje")
def get_cje_data():
    db = SessionLocal()
    try:
        db_records = db.query(StockCje).order_by(StockCje.sort_order).all()
        if db_records:
            name_list = [record.gpmc for record in db_records]
            cje_list = [record.cje for record in db_records]
            result = {
                "name_list": name_list,
                "cje_list": cje_list
            }
        else:
            result = cje()

        if "error" in result:
            return {
                "code": 500,
                "msg": "获取数据失败",
                "error": result["error"]
            }

        return {
            "code": 200,
            "msg": "success",
            "data": {
                "name_list": result["name_list"],
                "cje_list": result["cje_list"]
            }
        }
    finally:
        db.close()


@router.get("/xj")
def get_xj_data():
    db = SessionLocal()
    try:
        db_records = db.query(StockXj).order_by(StockXj.sort_order).all()
        if db_records:
            result = [
                {
                    "gpdm": record.gpdm,
                    "gpmc": record.gpmc,
                    "xj": record.xj
                }
                for record in db_records
            ]
        else:
            result = xj()

        if "error" in result:
            return {
                "code": 500,
                "msg": "获取数据失败",
                "error": result["error"]
            }

        return {
            "code": 200,
            "msg": "success",
            "data": {
                "list": result
            }
        }
    finally:
        db.close()


@router.get("/syl")
def get_syl_data():
    db = SessionLocal()
    try:
        db_records = db.query(StockSyl).order_by(StockSyl.sort_order).all()
        if db_records:
            name_list = [record.gpmc for record in db_records]
            syl_list = [record.syl for record in db_records]
            result = {
                "name_list": name_list,
                "syl_list": syl_list
            }
        else:
            result = syl()

        if "error" in result:
            return {
                "code": 500,
                "msg": "获取数据失败",
                "error": result["error"]
            }

        return {
            "code": 200,
            "msg": "success",
            "data": {
                "name_list": result["name_list"],
                "syl_list": result["syl_list"]
            }
        }
    finally:
        db.close()


@router.get("/single_trend")
def get_single_trend_data(codes: str = "1A0001", market: str = "16"):
    db = SessionLocal()
    try:
        db_record = db.query(StockSingleTrend).filter(
            StockSingleTrend.codes == codes,
            StockSingleTrend.market == market
        ).first()

        if db_record:
            result = json.loads(db_record.trend_data)
        else:
            result = single_trend(codes, market)

        if "error" in result:
            return {
                "code": 500,
                "msg": "获取数据失败",
                "error": result["error"]
            }

        return {
            "code": 200,
            "msg": "success",
            "data": {
                "list": result,
            }
        }
    finally:
        db.close()
