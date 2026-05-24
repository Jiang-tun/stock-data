# -*- coding: utf-8 -*-
# @Time    : 2026/5/24 10:00
# @Author  : 江个豚
from fastapi import APIRouter
from app.core.database import SessionLocal
from app.core.models import StockList
from app.services.analysis import zdf, cje, xj, syl
import json

router = APIRouter(prefix="/api", tags=["dashboard"])


@router.get("/dashboard/overview")
def get_dashboard_overview():
    """
    获取首页仪表盘汇总数据
    """
    db = SessionLocal()
    try:
        # 获取所有股票数据
        all_stocks = db.query(StockList).all()
        
        total_count = len(all_stocks)
        up_count = 0
        down_count = 0
        neutral_count = 0
        total_market_cap = 0
        total_pe = 0
        valid_pe_count = 0
        
        for stock in all_stocks:
            try:
                zdf_val = float(stock.zdf) if stock.zdf else 0
                if zdf_val > 0:
                    up_count += 1
                elif zdf_val < 0:
                    down_count += 1
                else:
                    neutral_count += 1
                
                # 计算总市值（去除"亿"字）
                if stock.ltsz:
                    try:
                        ltsz_str = str(stock.ltsz).replace('亿', '').replace(',', '').strip()
                        total_market_cap += float(ltsz_str)
                    except:
                        pass
                
                # 计算平均市盈率
                if stock.syl:
                    try:
                        pe_val = float(stock.syl)
                        if pe_val > 0:
                            total_pe += pe_val
                            valid_pe_count += 1
                    except:
                        pass
            except:
                continue
        
        avg_pe = round(total_pe / valid_pe_count, 2) if valid_pe_count > 0 else 0
        up_ratio = round((up_count / total_count * 100), 2) if total_count > 0 else 0
        
        # 获取成交额TOP10数据
        try:
            cje_data = cje()
        except:
            cje_data = {"name_list": [], "cje_list": []}
        
        # 获取涨跌幅分布数据
        try:
            zdf_data = zdf()
            # 统计涨跌幅区间
            distribution = [0] * 8  # -5以下, -5~-3, -3~-1, -1~0, 0~1, 1~3, 3~5, 5以上
            for stock in all_stocks:
                try:
                    zdf_val = float(stock.zdf) if stock.zdf else 0
                    if zdf_val < -5:
                        distribution[0] += 1
                    elif zdf_val < -3:
                        distribution[1] += 1
                    elif zdf_val < -1:
                        distribution[2] += 1
                    elif zdf_val < 0:
                        distribution[3] += 1
                    elif zdf_val < 1:
                        distribution[4] += 1
                    elif zdf_val < 3:
                        distribution[5] += 1
                    elif zdf_val < 5:
                        distribution[6] += 1
                    else:
                        distribution[7] += 1
                except:
                    continue
        except:
            distribution = [0] * 8
        
        return {
            "code": 200,
            "msg": "success",
            "data": {
                "overview": {
                    "total_stocks": total_count,
                    "up_stocks": up_count,
                    "down_stocks": down_count,
                    "up_ratio": up_ratio,
                    "total_market_cap": round(total_market_cap, 2),
                    "avg_pe": avg_pe
                },
                "turnover_top10": {
                    "name_list": cje_data.get("name_list", []),
                    "cje_list": cje_data.get("cje_list", [])
                },
                "change_distribution": distribution
            }
        }
    finally:
        db.close()
