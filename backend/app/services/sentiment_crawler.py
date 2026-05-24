# -*- coding: utf-8 -*-
"""财经舆情爬虫服务"""
import json
from datetime import datetime
from typing import Dict

import execjs
import requests
from app.core.config import settings

def crawl_10jqka_news() -> Dict:
    """
    爬取同花顺舆情数据

    返回格式：
    {
        "success": bool,
        "count": int,
        "message": str,
        "data": list[dict]  # 舆情数据列表
    }
    """
    news_list = []
    success_count = 0

    try:
        url = "https://news.10jqka.com.cn/tapp/news/push/stock/"
        # 尝试调用JS生成Cookie，失败则使用默认值
        with open(settings.COOKIE_JS_PATH, "r", encoding="utf-8") as f:
            js = f.read()
        res = execjs.compile(js)
        v = res.call('get_cookie')
        headers = {
            "Accept": "*/*",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Pragma": "no-cache",
            "Referer": "https://news.10jqka.com.cn/realtimenews.html",
            "Sec-Fetch-Dest": "empty",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Site": "same-origin",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
            "X-Requested-With": "XMLHttpRequest",
            "hexin-v": v,
            "sec-ch-ua": "\"Chromium\";v=\"148\", \"Google Chrome\";v=\"148\", \"Not/A)Brand\";v=\"99\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\""
        }
        cookies = {
            "_ga": "GA1.1.652941728.1771833420",
            "Hm_lvt_722143063e4892925903024537075d0d": "1771834509",
            "Hm_lvt_929f8b362150b1f77b477230541dbbc2": "1771834509",
            "Hm_lvt_f79b64788a4e377c608617fba4c736e2": "1775462242",
            "Hm_lvt_05d5f2837ec9bbcd2d0f732c048f3b32": "1775462242",
            "_clck": "1xsqmlz%7C2%7Cg50%7C0%7C0",
            "Hm_lvt_69929b9dce4c22a060bd22d703b2a280": "1777711150,1777733175,1779501958",
            "HMACCOUNT": "971B65A3A1A0E8B0",
            "userid": "ths_gu_fdd3297251b65145a6c164abf6320497",
            "Hm_lvt_9d25c03aef06fec6abea265b79509ba4": "1779502052",
            "Hm_lvt_5ff43a0af95c1b9abbed3ea7118d3837": "1779502054",
            "Hm_lpvt_9d25c03aef06fec6abea265b79509ba4": "1779502062",
            "Hm_lpvt_5ff43a0af95c1b9abbed3ea7118d3837": "1779502062",
            "Hm_lvt_78c58f01938e4d85eaf619eae71b4ed1": "1777711162,1777733185,1779502105",
            "searchGuide": "sg",
            "historystock": "603435%7C*%7C688813%7C*%7C688808%7C*%7C300632",
            "Hm_lpvt_78c58f01938e4d85eaf619eae71b4ed1": "1779502149",
            "Hm_lpvt_69929b9dce4c22a060bd22d703b2a280": "1779505423",
            "_ga_H2RK0R0681": "GS2.1.s1779505422$o13$g1$t1779505424$j58$l0$h0",
            "v": v
        }
        params = {
            "page": "1",
            "tag": "",
            "track": "website",
            "pagesize": "400"
        }

        response = requests.get(url, headers=headers, cookies=cookies, params=params, timeout=30)
        response.encoding = "utf-8"

        if response.status_code == 200:
            try:
                json_data = response.json()
                data_dict = json_data.get("data", {})
                news_items = data_dict.get("list", [])
                for item in news_items[:40]:
                        news_item = {
                            "news_id": str(item.get("id", hash(item.get("title", "")))),
                            "seq": str(len(news_list) + 1),
                            "title": item.get("title", ""),
                            "source": "10jqka",
                            "source_name": "同花顺",
                            "digest": item.get("digest", ""),
                            "short_summary": item.get("title", "")[:100],
                            "url": item.get("url", ""),
                            "app_url": "",
                            "share_url": "",
                            "pic_url": item.get("pic_url", ""),
                            "color": "",
                            "nature": "0",
                            "field": item.get("field", ""),
                            "stock_info": [],
                            "tags": [],
                            "tag_info": [],
                            "ctime": int(datetime.now().timestamp()),
                            "rtime": item.get("rtime", int(datetime.now().timestamp()))
                        }
                        news_list.append(news_item)
                        success_count += 1
                else:
                    error_message = "API返回格式错误"
            except json.JSONDecodeError:
                error_message = "响应不是有效的JSON格式"
        else:
            error_message = f"HTTP状态码: {response.status_code}"

    except Exception as e:
        error_message = str(e)

    return {
        "success": success_count > 0,
        "count": success_count,
        "message": error_message or "采集完成",
        "data": news_list
    }


def crawl_news_sentiment() -> Dict:
    """
    舆情数据采集入口函数

    返回格式：
    {
        "success": bool,
        "count": int,
        "message": str,
        "data": {
            "10jqka": {"success": bool, "count": int}
        }
    }
    """
    results = {}
    results["10jqka"] = crawl_10jqka_news()

    total_count = results["10jqka"].get("count", 0)

    return {
        "success": total_count > 0,
        "count": total_count,
        "message": "采集完成" if total_count > 0 else "采集失败",
        "data": results
    }


def analyze_sentiment(title: str, content: str = "") -> Dict:
    """
    情感分析函数

    参数:
    - title: 新闻标题
    - content: 新闻内容

    返回格式：
    {
        "sentiment": "positive/negative/neutral",
        "score": float  # -1到1之间的分数
    }
    """
    positive_keywords = ["涨", "突破", "增长", "利好", "上升", "创新高", "收益", "盈利", "增长", "看好", "推荐", "买入"]
    negative_keywords = ["跌", "下跌", "亏损", "利空", "下降", "创新低", "风险", "警告", "减持", "看空", "卖出", "预警"]

    text = title + content
    positive_count = sum(1 for kw in positive_keywords if kw in text)
    negative_count = sum(1 for kw in negative_keywords if kw in text)

    if positive_count > negative_count:
        sentiment = "positive"
        score = 0.3 + (positive_count - negative_count) * 0.1
    elif negative_count > positive_count:
        sentiment = "negative"
        score = -0.3 - (negative_count - positive_count) * 0.1
    else:
        sentiment = "neutral"
        score = 0.0

    score = max(-1.0, min(1.0, score))

    return {
        "sentiment": sentiment,
        "score": round(score, 2)
    }
