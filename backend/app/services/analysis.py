# -*- coding: utf-8 -*-
# @Time    : 2026/4/6 17:26
# @Author  : 江个豚
import execjs
import requests
from lxml import etree
from app.core.database import SessionLocal
from app.core.models import StockZdf, StockCje, StockXj, StockSyl, StockSingleTrend
from app.core.config import settings
import json


def zdf():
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

    url = "https://q.10jqka.com.cn/index/index/board/all/field/zdf/order/desc/page/1/ajax/1/"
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
        }
        stock_list.append(item)

    db = SessionLocal()
    try:
        db.query(StockZdf).delete()
        db_record = StockZdf(raw_data=json.dumps(stock_list))
        db.add(db_record)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"保存涨跌幅数据到数据库失败: {e}")
    finally:
        db.close()

    return stock_list


def cje():
    name_list = []
    cje_list = []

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

    url = "https://q.10jqka.com.cn/index/index/board/all/field/cje/order/desc/page/1/ajax/1/"
    response = requests.get(url, headers=headers, cookies=cookies)
    html_content = response.text

    tree = etree.HTML(html_content)
    rows = tree.xpath("//table[contains(@class,'m-pager-table')]/tbody/tr")

    for idx, row in enumerate(rows[:10]):
        name = ''.join(row.xpath("./td[3]//text()")).strip()
        cje = ''.join(row.xpath("./td[11]/text()")).strip()
        name_list.append(name)
        cje_list.append(cje)

        db = SessionLocal()
        try:
            db.query(StockCje).filter(StockCje.sort_order == idx + 1).delete()
            db_record = StockCje(gpmc=name, cje=float(cje) if cje else 0, sort_order=idx + 1)
            db.add(db_record)
            db.commit()
        except Exception as e:
            db.rollback()
            print(f"保存成交额数据到数据库失败: {e}")
        finally:
            db.close()

    return {
        "name_list": name_list,
        "cje_list": cje_list
    }


def xj():
    result = []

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

    url = "https://q.10jqka.com.cn/index/index/board/all/field/xj/order/desc/page/1/ajax/1/"
    response = requests.get(url, headers=headers, cookies=cookies)
    html_content = response.text

    tree = etree.HTML(html_content)
    rows = tree.xpath("//table[contains(@class,'m-pager-table')]/tbody/tr")

    for idx, row in enumerate(rows[:10]):
        item = {
            "gpdm": ''.join(row.xpath("./td[2]//text()")).strip(),
            "gpmc": ''.join(row.xpath("./td[3]//text()")).strip(),
            "xj": ''.join(row.xpath("./td[4]/text()")).strip()
        }
        result.append(item)

        db = SessionLocal()
        try:
            db.query(StockXj).filter(StockXj.sort_order == idx + 1).delete()
            db_record = StockXj(
                gpdm=item["gpdm"],
                gpmc=item["gpmc"],
                xj=item["xj"],
                sort_order=idx + 1
            )
            db.add(db_record)
            db.commit()
        except Exception as e:
            db.rollback()
            print(f"保存现价数据到数据库失败: {e}")
        finally:
            db.close()

    return result


def syl():
    name_list = []
    syl_list = []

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

    url = "https://q.10jqka.com.cn/index/index/board/all/field/syl/order/desc/page/1/ajax/1/"
    response = requests.get(url, headers=headers, cookies=cookies)
    html_content = response.text

    tree = etree.HTML(html_content)
    rows = tree.xpath("//table[contains(@class,'m-pager-table')]/tbody/tr")

    for idx, row in enumerate(rows[:10]):
        name = ''.join(row.xpath("./td[3]//text()")).strip()
        syl = ''.join(row.xpath("./td[14]/text()")).strip()
        name_list.append(name)
        syl_list.append(syl)

        db = SessionLocal()
        try:
            db.query(StockSyl).filter(StockSyl.sort_order == idx + 1).delete()
            db_record = StockSyl(gpmc=name, syl=syl, sort_order=idx + 1)
            db.add(db_record)
            db.commit()
        except Exception as e:
            db.rollback()
            print(f"保存市盈率数据到数据库失败: {e}")
        finally:
            db.close()

    return {
        "name_list": name_list,
        "syl_list": syl_list
    }


def single_trend(codes="1A0001", market="16"):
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

    url = f"https://q.10jqka.com.cn/trend/index/getDataAjax/?code={market}{codes}&type=mshift_KLine15m&market=6&_=0"
    response = requests.get(url, headers=headers, cookies=cookies)
    data = response.json()

    db = SessionLocal()
    try:
        db_record = db.query(StockSingleTrend).filter(
            StockSingleTrend.codes == codes,
            StockSingleTrend.market == market
        ).first()

        if db_record:
            db_record.trend_data = json.dumps(data)
        else:
            db_record = StockSingleTrend(
                codes=codes,
                market=market,
                trend_data=json.dumps(data)
            )
            db.add(db_record)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"保存单只股票趋势数据到数据库失败: {e}")
    finally:
        db.close()

    return data
