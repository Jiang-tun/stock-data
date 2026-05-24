# -*- coding: utf-8 -*-
# @Time    : 2026/4/8 08:12
# @Author  : 江个豚
from fastapi import APIRouter
from pydantic import BaseModel
from app.services.ai_agent import StockAIAssistant

router = APIRouter(prefix="/api/ai", tags=["ai"])

ai_assistant = StockAIAssistant()


class ChatRequest(BaseModel):
    question: str


@router.post("/chat")
def ai_chat(request: ChatRequest):
    """
    AI 股票分析助手接口
    """
    try:
        response = ai_assistant.chat(request.question)
        return {
            "code": 200,
            "msg": "success",
            "data": {
                "question": request.question,
                "response": response
            }
        }
    except Exception as e:
        return {
            "code": 500,
            "msg": "AI 对话失败",
            "error": str(e)
        }
