# -*- coding: utf-8 -*-
# @Time    : 2026/4/6 17:26
# @Author  : 江个豚
import execjs
import requests
from lxml import etree
from app.core.database import SessionLocal
from app.core.models import StockList
from app.core.config import settings


def get_stock_data(stock_type, page):
    stock_list = []

    with open(settings.COOKIE_JS_PATH, "r", encoding="utf-8") as f:
        js = f.read()
    res = execjs.compile(js)
    v = res.call('get_cookie')

    headers = {
        "Accept": "text/html, */*; q=0.01",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Pragma": "no-cache",
        "Referer": "https://q.10jqka.com.cn/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
        "X-Requested-With": "XMLHttpRequest",
        "hexin-v": v,
        "sec-ch-ua": "\"Chromium\";v=\"146\", \"Not-A.Brand\";v=\"24\", \"Google Chrome\";v=\"146\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"Windows\""
    }
    cookies = {
        "Hm_lvt_9d25c03aef06fec6abea265b79509ba4": "1775467481",
        "HMACCOUNT": "F5265FF55E36C3B7",
        "Hm_lvt_6dc19a3987135225beb977a0b9931a25": "1775467481",
        "Hm_lpvt_6dc19a3987135225beb977a0b9931a25": "1775467495",
        "Hm_lpvt_9d25c03aef06fec6abea265b79509ba4": "1775467495",
        "v": v
    }
    for i in range(1, page + 1):
        url = f"https://q.10jqka.com.cn/index/index/board/{stock_type}/field/zdf/order/desc/page/{page}/ajax/1/"
        response = requests.get(url, headers=headers, cookies=cookies)
        html_content = response.text

        tree = etree.HTML(html_content)
        rows = tree.xpath("//table[contains(@class,'m-pager-table')]/tbody/tr")

        for row in rows:
            item = {
                "gpdm": ''.join(row.xpath("./td[2]//text()")).strip(),
                "gpmc": ''.join(row.xpath("./td[3]//text()")).strip(),
                "xj": ''.join(row.xpath("./td[4]/text()")).strip(),
                "zdf": ''.join(row.xpath("./td[5]/text()")).strip(),
                "zd": ''.join(row.xpath("./td[6]/text()")).strip(),
                "zs": ''.join(row.xpath("./td[7]/text()")).strip(),
                "hs": ''.join(row.xpath("./td[8]/text()")).strip(),
                "lb": ''.join(row.xpath("./td[9]/text()")).strip(),
                "zf": ''.join(row.xpath("./td[10]/text()")).strip(),
                "cje": ''.join(row.xpath("./td[11]/text()")).strip(),
                "ltg": ''.join(row.xpath("./td[12]/text()")).strip(),
                "ltsz": ''.join(row.xpath("./td[13]/text()")).strip(),
                "syl": ''.join(row.xpath("./td[14]/text()")).strip(),
            }
            stock_list.append(item)

    db = SessionLocal()
    try:
        db.query(StockList).filter(
            StockList.stock_type == stock_type,
            StockList.page_num <= page
        ).delete()

        for idx, item in enumerate(stock_list):
            db_record = StockList(
                stock_type=stock_type,
                gpdm=item["gpdm"],
                gpmc=item["gpmc"],
                xj=item["xj"],
                zdf=item["zdf"],
                zd=item["zd"],
                zs=item["zs"],
                hs=item["hs"],
                lb=item["lb"],
                zf=item["zf"],
                cje=item["cje"],
                ltg=item["ltg"],
                ltsz=item["ltsz"],
                syl=item["syl"],
                sort_order=idx + 1,
                page_num=(idx // 30) + 1
            )
            db.add(db_record)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"保存股票列表数据到数据库失败: {e}")
    finally:
        db.close()

    return {
        "list": stock_list,
        "total_page": page
    }
