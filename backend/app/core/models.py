# -*- coding: utf-8 -*-
# @Time    : 2026/4/11
# @Author  : 江个豚
from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from app.core.database import Base
import json


class SysUser(Base):
    __tablename__ = "sys_user"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, comment="用户名")
    password = Column(String(255), nullable=False, comment="密码")
    nickname = Column(String(50), comment="昵称")
    email = Column(String(100), comment="邮箱")
    phone = Column(String(20), comment="手机号")
    avatar = Column(String(500), comment="头像URL")
    status = Column(Integer, default=1, comment="状态: 0-禁用, 1-启用")
    last_login_at = Column(DateTime, comment="最后登录时间")
    last_login_ip = Column(String(50), comment="最后登录IP")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'nickname': self.nickname,
            'email': self.email,
            'phone': self.phone,
            'avatar': self.avatar,
            'status': self.status,
            'last_login_at': self.last_login_at.strftime('%Y-%m-%d %H:%M:%S') if self.last_login_at else None,
            'last_login_ip': self.last_login_ip,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }


class StockZdf(Base):
    __tablename__ = "stock_zdf"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    raw_data = Column(Text, comment="原始JSON数据")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class StockCje(Base):
    __tablename__ = "stock_cje"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    gpmc = Column(String(50), comment="股票名称")
    cje = Column(Float, comment="成交额(亿)")
    sort_order = Column(Integer, comment="排序序号")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class StockXj(Base):
    __tablename__ = "stock_xj"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    gpdm = Column(String(20), comment="股票代码")
    gpmc = Column(String(50), comment="股票名称")
    xj = Column(String(20), comment="现价")
    sort_order = Column(Integer, comment="排序序号")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class StockSyl(Base):
    __tablename__ = "stock_syl"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    gpmc = Column(String(50), comment="股票名称")
    syl = Column(String(20), comment="市盈率")
    sort_order = Column(Integer, comment="排序序号")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class StockSingleTrend(Base):
    __tablename__ = "stock_single_trend"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    codes = Column(String(20), comment="股票代码")
    market = Column(String(10), comment="市场代码")
    trend_data = Column(Text, comment="趋势数据JSON")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class StockList(Base):
    __tablename__ = "stock_list"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    stock_type = Column(String(20), comment="股票类型")
    gpdm = Column(String(20), comment="股票代码")
    gpmc = Column(String(50), comment="股票名称")
    xj = Column(String(20), comment="现价")
    zdf = Column(String(20), comment="涨跌幅")
    zd = Column(String(20), comment="涨跌")
    zs = Column(String(20), comment="昨收")
    hs = Column(String(20), comment="换手")
    lb = Column(String(20), comment="量比")
    zf = Column(String(20), comment="振幅")
    cje = Column(String(20), comment="成交额")
    ltg = Column(String(20), comment="流通股")
    ltsz = Column(String(20), comment="流通市值")
    syl = Column(String(20), comment="市盈率")
    sort_order = Column(Integer, comment="排序序号")
    page_num = Column(Integer, comment="页码")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class SchedulerConfig(Base):
    __tablename__ = "scheduler_config"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    enabled = Column(Integer, default=0, comment="是否启用: 0-禁用, 1-启用")
    stock_type = Column(String(20), default="all", comment="股票类型: all/hs/ss/cyb/kcb")
    pages = Column(Integer, default=1, comment="采集页数")
    hour = Column(Integer, default=9, comment="执行小时")
    minute = Column(Integer, default=30, comment="执行分钟")
    interval_hours = Column(Integer, default=2, comment="执行间隔(小时)")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class NewsSentiment(Base):
    __tablename__ = "news_sentiment"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    news_id = Column(String(50), comment="新闻ID")
    seq = Column(String(50), comment="序列号")
    title = Column(String(300), comment="舆情标题")
    source = Column(String(50), comment="来源平台: eastmoney/10jqka")
    source_name = Column(String(50), comment="来源名称")
    digest = Column(Text, comment="内容摘要")
    short_summary = Column(String(500), comment="短摘要")
    url = Column(String(500), comment="原文链接")
    app_url = Column(String(500), comment="APP链接")
    share_url = Column(String(500), comment="分享链接")
    pic_url = Column(String(500), comment="图片链接")
    color = Column(String(10), comment="颜色标记")
    nature = Column(String(20), comment="性质")
    field = Column(String(50), comment="领域/行业")
    stock_info = Column(Text, comment="相关股票JSON")
    tags = Column(Text, comment="标签列表JSON")
    tag_info = Column(Text, comment="标签信息JSON")
    sentiment = Column(String(10), comment="情感倾向: positive/negative/neutral")
    sentiment_score = Column(Float, comment="情感得分: -1到1")
    ctime = Column(Integer, comment="创建时间戳")
    rtime = Column(Integer, comment="发布时间戳")
    publish_time = Column(DateTime, comment="发布时间(格式化)")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        {'comment': '财经舆情数据表'},
    )

    def to_dict(self):
        return {
            'id': self.id,
            'news_id': self.news_id,
            'seq': self.seq,
            'title': self.title,
            'source': self.source,
            'source_name': self.source_name,
            'digest': self.digest,
            'short_summary': self.short_summary,
            'url': self.url,
            'app_url': self.app_url,
            'share_url': self.share_url,
            'pic_url': self.pic_url,
            'color': self.color,
            'nature': self.nature,
            'field': self.field,
            'stock_info': json.loads(self.stock_info) if self.stock_info else [],
            'tags': json.loads(self.tags) if self.tags else [],
            'tag_info': json.loads(self.tag_info) if self.tag_info else [],
            'sentiment': self.sentiment,
            'sentiment_score': self.sentiment_score,
            'ctime': self.ctime,
            'rtime': self.rtime,
            'publish_time': self.publish_time.strftime('%Y-%m-%d %H:%M:%S') if self.publish_time else None,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None,
        }
