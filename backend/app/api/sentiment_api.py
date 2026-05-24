# -*- coding: utf-8 -*-
"""财经舆情数据API"""

from fastapi import APIRouter, Query
from datetime import datetime, timedelta
from app.core.database import SessionLocal
from app.core.models import NewsSentiment
from typing import Optional
from app.services.sentiment_crawler import crawl_10jqka_news, analyze_sentiment
import json

router = APIRouter(prefix="/api/sentiment", tags=["sentiment"])


@router.get("/statistics")
def get_sentiment_statistics(
    days: Optional[int] = Query(7, description="统计最近几天的数据")
):
    """
    获取舆情情感分布统计（用于饼图）

    返回格式：
    {
        "positive": 数量,
        "negative": 数量,
        "neutral": 数量
    }
    """
    db = SessionLocal()
    try:
        start_time = datetime.now() - timedelta(days=days)

        positive_count = db.query(NewsSentiment).filter(
            NewsSentiment.sentiment == "positive",
            NewsSentiment.created_at >= start_time
        ).count()

        negative_count = db.query(NewsSentiment).filter(
            NewsSentiment.sentiment == "negative",
            NewsSentiment.created_at >= start_time
        ).count()

        neutral_count = db.query(NewsSentiment).filter(
            NewsSentiment.sentiment == "neutral",
            NewsSentiment.created_at >= start_time
        ).count()

        total = positive_count + negative_count + neutral_count

        return {
            "code": 200,
            "msg": "success",
            "data": {
                "positive": positive_count,
                "negative": negative_count,
                "neutral": neutral_count,
                "total": total,
                "statistics": [
                    {"name": "正面", "value": positive_count},
                    {"name": "负面", "value": negative_count},
                    {"name": "中性", "value": neutral_count}
                ]
            }
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": "获取统计数据失败",
            "error": str(e)
        }
    finally:
        db.close()


@router.get("/list")
def get_sentiment_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sentiment: Optional[str] = Query(None, description="筛选情感类型: positive/negative/neutral"),
    source: Optional[str] = Query(None, description="筛选来源平台: eastmoney/10jqka")
):
    """
    获取舆情列表（分页）
    """
    db = SessionLocal()
    try:
        query = db.query(NewsSentiment)

        if sentiment:
            query = query.filter(NewsSentiment.sentiment == sentiment)
        if source:
            query = query.filter(NewsSentiment.source == source)

        total = query.count()
        offset = (page - 1) * page_size
        items = query.order_by(NewsSentiment.created_at.desc()).offset(offset).limit(page_size).all()

        result = []
        for item in items:
            result.append(item.to_dict())

        return {
            "code": 200,
            "msg": "success",
            "data": {
                "list": result,
                "total": total,
                "page": page,
                "page_size": page_size
            }
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": "获取舆情列表失败",
            "error": str(e)
        }
    finally:
        db.close()


@router.post("/collect")
def collect_sentiment():
    """
    采集舆情数据并保存到数据库
    """
    db = SessionLocal()
    try:
        # 调用爬虫采集数据
        result = crawl_10jqka_news()
        
        if not result.get("success"):
            return {
                "code": 500,
                "msg": "采集失败",
                "error": result.get("message", "未知错误")
            }

        news_items = result.get("data", [])
        saved_count = 0
        skipped_count = 0

        for item in news_items:
            # 检查是否已存在
            exists = db.query(NewsSentiment).filter(
                NewsSentiment.news_id == str(item.get("news_id", ""))
            ).first()
            
            if exists:
                skipped_count += 1
                continue

            # 进行情感分析
            title = item.get("title", "")
            digest = item.get("digest", "")
            sentiment_result = analyze_sentiment(title, digest)

            # 创建数据库记录
            field_value = item.get("field", "")
            if isinstance(field_value, list):
                # 处理列表中的字典或字符串
                field_items = []
                for item_field in field_value:
                    if isinstance(item_field, dict):
                        # 如果是字典，尝试获取name字段或转换为JSON
                        field_items.append(item_field.get("name", str(item_field)))
                    else:
                        field_items.append(str(item_field))
                field_value = ",".join(field_items) if field_items else ""
            
            news_sentiment = NewsSentiment(
                news_id=str(item.get("news_id", hash(title))),
                seq=item.get("seq", ""),
                title=title,
                source="10jqka",
                source_name=item.get("source_name", "同花顺"),
                digest=digest,
                short_summary=item.get("short_summary", title[:100]),
                url=item.get("url", ""),
                app_url=item.get("app_url", ""),
                share_url=item.get("share_url", ""),
                pic_url=item.get("pic_url", ""),
                color=item.get("color", ""),
                nature=item.get("nature", "0"),
                field=field_value,
                stock_info=json.dumps(item.get("stock", [])),
                tags=json.dumps(item.get("tags", [])),
                tag_info=json.dumps(item.get("tagInfo", [])),
                sentiment=sentiment_result.get("sentiment", "neutral"),
                sentiment_score=sentiment_result.get("score", 0.0),
                ctime=int(item.get("ctime", datetime.now().timestamp())),
                rtime=int(item.get("rtime", datetime.now().timestamp())),
                publish_time=datetime.fromtimestamp(int(item.get("rtime", datetime.now().timestamp())))
            )
            
            db.add(news_sentiment)
            saved_count += 1

        db.commit()

        return {
            "code": 200,
            "msg": "采集完成",
            "data": {
                "total_collected": len(news_items),
                "saved": saved_count,
                "skipped": skipped_count
            }
        }
    except Exception as e:
        db.rollback()
        return {
            "code": 500,
            "msg": "采集失败",
            "error": str(e)
        }
    finally:
        db.close()
