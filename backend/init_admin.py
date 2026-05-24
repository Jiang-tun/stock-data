# -*- coding: utf-8 -*-
import os
import sys

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

import bcrypt
from sqlalchemy import text
from app.core.database import engine, Base, get_db

def create_admin_user():
    hashed = bcrypt.hashpw('admin'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS sys_user (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                nickname VARCHAR(50),
                email VARCHAR(100),
                phone VARCHAR(20),
                avatar VARCHAR(500),
                status INT DEFAULT 1,
                last_login_at DATETIME,
                last_login_ip VARCHAR(50),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_username (username),
                INDEX idx_status (status)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统用户表'
        """))
        conn.commit()

        result = conn.execute(text("SELECT id FROM sys_user WHERE username = 'admin'"))
        if result.fetchone():
            conn.execute(text("UPDATE sys_user SET password = :password WHERE username = 'admin'"), {"password": hashed})
            conn.commit()
            print("✅ 管理员密码已更新")
        else:
            conn.execute(text("""
                INSERT INTO sys_user (username, password, nickname, status)
                VALUES ('admin', :password, '管理员', 1)
            """), {"password": hashed})
            conn.commit()
            print("✅ 管理员用户已创建")

if __name__ == "__main__":
    create_admin_user()
    print("完成！")
