# -*- coding: utf-8 -*-
# @Time    : 2026/4/8 08:12
# @Author  : 江个豚
"""
股票数据分析助手
使用 LangChain 调用本地 Ollama 模型 gemma2:9b
"""
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import json
from app.core.database import SessionLocal
from app.core.models import StockZdf, StockCje, StockXj, StockSyl, StockSingleTrend, StockList
from app.core.config import settings


class StockAIAssistant:
    def __init__(self):
        self.llm = ChatOllama(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.7,
            max_tokens=1000
        )

        self.system_prompt = """
你是一个专业的股票数据分析助手，名为「股神」。
你的职责是：
1. 基于用户的问题，分析股票数据
2. 提供专业、准确的股票分析
3. 回答用户关于股票市场的问题
4. 解释分析结果，使用通俗易懂的语言

你可以访问以下数据源：
- 涨跌幅数据（stock_zdf）
- 成交额数据（stock_cje）
- 现价数据（stock_xj）
- 市盈率数据（stock_syl）
- 单只股票趋势（stock_single_trend）
- 股票数据列表（stock_list）

请保持回答专业、客观，避免使用过于技术化的术语，确保用户能够理解。
"""

        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("human", "{question}")
        ])

        self.chain = self.prompt_template | self.llm | StrOutputParser()

    def get_stock_data(self, data_type):
        """
        从数据库获取股票数据
        """
        db = SessionLocal()
        try:
            if data_type == "zdf":
                record = db.query(StockZdf).first()
                return json.loads(record.raw_data) if record else []
            elif data_type == "cje":
                records = db.query(StockCje).order_by(StockCje.sort_order).all()
                return [{"gpmc": r.gpmc, "cje": r.cje} for r in records]
            elif data_type == "xj":
                records = db.query(StockXj).order_by(StockXj.sort_order).all()
                return [{"gpdm": r.gpdm, "gpmc": r.gpmc, "xj": r.xj} for r in records]
            elif data_type == "syl":
                records = db.query(StockSyl).order_by(StockSyl.sort_order).all()
                return [{"gpmc": r.gpmc, "syl": r.syl} for r in records]
            elif data_type == "stock_list":
                records = db.query(StockList).order_by(StockList.sort_order).limit(10).all()
                return [
                    {
                        "gpdm": r.gpdm,
                        "gpmc": r.gpmc,
                        "xj": r.xj,
                        "zdf": r.zdf
                    }
                    for r in records
                ]
            return []
        finally:
            db.close()

    def analyze_stock_data(self, data_type):
        """
        分析股票数据
        """
        data = self.get_stock_data(data_type)
        if not data:
            return f"暂无 {data_type} 数据"

        if data_type == "zdf":
            return f"涨跌幅数据：{json.dumps(data, ensure_ascii=False)}"
        elif data_type == "cje":
            return f"成交额前10名：{json.dumps(data, ensure_ascii=False)}"
        elif data_type == "xj":
            return f"现价前10名：{json.dumps(data, ensure_ascii=False)}"
        elif data_type == "syl":
            return f"市盈率前10名：{json.dumps(data, ensure_ascii=False)}"
        elif data_type == "stock_list":
            return f"股票列表前10名：{json.dumps(data, ensure_ascii=False)}"
        return "数据分析完成"

    def chat(self, question):
        """
        与 AI 助手对话
        """
        if "涨跌幅" in question:
            data_info = self.analyze_stock_data("zdf")
            question = f"{question}\n\n参考数据：{data_info}"
        elif "成交额" in question:
            data_info = self.analyze_stock_data("cje")
            question = f"{question}\n\n参考数据：{data_info}"
        elif "现价" in question:
            data_info = self.analyze_stock_data("xj")
            question = f"{question}\n\n参考数据：{data_info}"
        elif "市盈率" in question:
            data_info = self.analyze_stock_data("syl")
            question = f"{question}\n\n参考数据：{data_info}"
        elif "股票列表" in question or "股票数据" in question:
            data_info = self.analyze_stock_data("stock_list")
            question = f"{question}\n\n参考数据：{data_info}"

        try:
            response = self.chain.invoke({"question": question})
            return response
        except Exception as e:
            return f"抱歉，出现错误：{str(e)}"


if __name__ == "__main__":
    print("=== 股票数据分析助手 ===")
    print("输入 'exit' 退出对话")
    print("\n你可以问：")
    print("- 涨跌幅情况如何？")
    print("- 成交额前10名有哪些？")
    print("- 现价最高的股票有哪些？")
    print("- 市盈率前10名是哪些？")
    print("- 股票列表情况如何？")
    print("- 帮我分析一下当前市场")
    print("\n")

    assistant = StockAIAssistant()

    while True:
        user_input = input("你：")
        if user_input.lower() == "exit":
            print("再见！")
            break

        response = assistant.chat(user_input)
        print("江个豚：" + response)
        print("\n" + "-" * 50 + "\n")
