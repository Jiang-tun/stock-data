# -*- coding: utf-8 -*-
# @Time    : 2026/5/24 10:10
# @Author  : 江个豚
from fastapi import APIRouter
from sqlalchemy import func
from app.core.database import SessionLocal
from app.core.models import StockList, NewsSentiment, StockSingleTrend
from app.services.analysis import xj, syl
import json

router = APIRouter(prefix="/api", tags=["analysis"])


@router.get("/analysis/overview")
def get_analysis_overview():
    """
    获取数据分析页面汇总数据
    """
    db = SessionLocal()
    try:
        # 获取所有股票数据
        all_stocks = db.query(StockList).all()
        
        # 统计舆情数据
        sentiment_stats = db.query(
            NewsSentiment.sentiment,
            func.count(NewsSentiment.id)
        ).group_by(NewsSentiment.sentiment).all()
        
        sentiment_data = {
            "positive": 0,
            "negative": 0,
            "neutral": 0
        }
        
        for sentiment, count in sentiment_stats:
            if sentiment in sentiment_data:
                sentiment_data[sentiment] = count
        
        # 舆情数据列表（最近50条）
        recent_news = db.query(NewsSentiment).order_by(
            NewsSentiment.publish_time.desc()
        ).limit(50).all()
        
        news_list = []
        for news in recent_news:
            news_list.append({
                "id": news.id,
                "title": news.title,
                "content": news.short_summary,
                "source": news.source_name,
                "sentiment": news.sentiment,
                "sentiment_score": news.sentiment_score,
                "published_at": news.publish_time.strftime("%Y-%m-%d %H:%M:%S") if news.publish_time else "",
                "url": news.url
            })
        
        # 获取市盈率TOP10数据
        try:
            syl_data = syl()
        except:
            syl_data = {"name_list": [], "syl_list": []}
        
        # 获取现价数据（从数据库获取TOP10）
        try:
            price_stocks = db.query(StockList).order_by(StockList.xj.desc()).limit(10).all()
            seen = set()
            xj_data = []
            for stock in price_stocks:
                if stock.xj and stock.gpdm not in seen:
                    seen.add(stock.gpdm)
                    xj_data.append({"gpdm": stock.gpdm, "gpmc": stock.gpmc, "xj": stock.xj})
        except:
            xj_data = []
        
        # 获取指数趋势数据（从数据库读取）
        try:
            sh_record = db.query(StockSingleTrend).filter(
                StockSingleTrend.codes == "1A0001",
                StockSingleTrend.market == "16"
            ).first()
            sh_trend = json.loads(sh_record.trend_data) if sh_record and sh_record.trend_data else []
        except:
            sh_trend = []

        try:
            sz_record = db.query(StockSingleTrend).filter(
                StockSingleTrend.codes == "399001",
                StockSingleTrend.market == "32"
            ).first()
            sz_trend = json.loads(sz_record.trend_data) if sz_record and sz_record.trend_data else []
        except:
            sz_trend = []

        try:
            cyb_record = db.query(StockSingleTrend).filter(
                StockSingleTrend.codes == "399006",
                StockSingleTrend.market == "32"
            ).first()
            cyb_trend = json.loads(cyb_record.trend_data) if cyb_record and cyb_record.trend_data else []
        except:
            cyb_trend = []
        
        # 计算涨跌幅分布
        distribution = [0] * 6  # -10%以下, -10%~-5%, -5%~0%, 0%~5%, 5%~10%, 10%以上
        for stock in all_stocks:
            try:
                zdf_val = float(stock.zdf) if stock.zdf else 0
                if zdf_val < -10:
                    distribution[0] += 1
                elif zdf_val < -5:
                    distribution[1] += 1
                elif zdf_val < 0:
                    distribution[2] += 1
                elif zdf_val < 5:
                    distribution[3] += 1
                elif zdf_val < 10:
                    distribution[4] += 1
                else:
                    distribution[5] += 1
            except:
                continue
        
        return {
            "code": 200,
            "msg": "success",
            "data": {
                "sentiment": {
                    "positive": sentiment_data["positive"],
                    "negative": sentiment_data["negative"],
                    "neutral": sentiment_data["neutral"],
                    "total": sum(sentiment_data.values())
                },
                "news_list": news_list,
                "pe_top10": {
                    "name_list": syl_data.get("name_list", []),
                    "syl_list": syl_data.get("syl_list", [])
                },
                "price_ranking": xj_data,
                "index_trends": {
                    "sh": sh_trend,
                    "sz": sz_trend,
                    "cyb": cyb_trend
                },
                "change_distribution": distribution
            }
        }
    finally:
        db.close()
