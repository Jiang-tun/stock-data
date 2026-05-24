# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime
import bcrypt

from app.core.database import get_db
from app.core.models import SysUser

router = APIRouter(prefix="/api/user", tags=["用户管理"])


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    code: int
    msg: str
    data: dict = None


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    except Exception:
        return False


def hash_password(password: str) -> str:
    return bcrypt.hashpw(
        password.encode('utf-8'),
        bcrypt.gensalt()
    ).decode('utf-8')


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(SysUser).filter(SysUser.username == request.username).first()

    if not user:
        return LoginResponse(code=401, msg="用户名或密码错误")

    if user.status != 1:
        return LoginResponse(code=403, msg="账号已被禁用")

    if not verify_password(request.password, user.password):
        return LoginResponse(code=401, msg="用户名或密码错误")

    user.last_login_at = datetime.now()
    user.last_login_ip = "127.0.0.1"
    db.commit()

    return LoginResponse(
        code=200,
        msg="登录成功",
        data={
            "user_id": user.id,
            "username": user.username,
            "nickname": user.nickname or user.username
        }
    )


@router.post("/register", response_model=LoginResponse)
def register(request: LoginRequest, db: Session = Depends(get_db)):
    existing_user = db.query(SysUser).filter(SysUser.username == request.username).first()

    if existing_user:
        return LoginResponse(code=400, msg="用户名已存在")

    new_user = SysUser(
        username=request.username,
        password=hash_password(request.password),
        nickname=request.username,
        status=1
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return LoginResponse(
        code=200,
        msg="注册成功",
        data={
            "user_id": new_user.id,
            "username": new_user.username,
            "nickname": new_user.nickname
        }
    )


@router.get("/info", response_model=LoginResponse)
def get_user_info(username: str, db: Session = Depends(get_db)):
    user = db.query(SysUser).filter(SysUser.username == username).first()

    if not user:
        return LoginResponse(code=404, msg="用户不存在")

    return LoginResponse(
        code=200,
        msg="获取成功",
        data=user.to_dict()
    )
