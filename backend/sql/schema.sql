-- 股票数据数据库表结构
-- 创建日期: 2026-04-11

-- 创建数据库
CREATE DATABASE IF NOT EXISTS stock_data DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE stock_data;

-- 1. 涨跌幅数据表
DROP TABLE IF EXISTS stock_zdf;
CREATE TABLE stock_zdf (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    raw_data TEXT COMMENT '原始JSON数据',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='涨跌幅数据表';

-- 2. 成交额数据表
DROP TABLE IF EXISTS stock_cje;
CREATE TABLE stock_cje (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    gpmc VARCHAR(50) COMMENT '股票名称',
    cje FLOAT COMMENT '成交额(亿)',
    sort_order INT COMMENT '排序序号',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_sort_order (sort_order),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='成交额数据表';

-- 3. 现价数据表
DROP TABLE IF EXISTS stock_xj;
CREATE TABLE stock_xj (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    gpdm VARCHAR(20) COMMENT '股票代码',
    gpmc VARCHAR(50) COMMENT '股票名称',
    xj VARCHAR(20) COMMENT '现价',
    sort_order INT COMMENT '排序序号',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_gpdm (gpdm),
    INDEX idx_sort_order (sort_order),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='现价数据表';

-- 4. 市盈率数据表
DROP TABLE IF EXISTS stock_syl;
CREATE TABLE stock_syl (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    gpmc VARCHAR(50) COMMENT '股票名称',
    syl VARCHAR(20) COMMENT '市盈率',
    sort_order INT COMMENT '排序序号',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_sort_order (sort_order),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='市盈率数据表';

-- 5. 单只股票趋势数据表
DROP TABLE IF EXISTS stock_single_trend;
CREATE TABLE stock_single_trend (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    codes VARCHAR(20) COMMENT '股票代码',
    market VARCHAR(10) COMMENT '市场代码',
    trend_data TEXT COMMENT '趋势数据JSON',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY uk_code_market (codes, market),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='单只股票趋势数据表';

-- 6. 股票数据列表表
DROP TABLE IF EXISTS stock_list;
CREATE TABLE stock_list (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    stock_type VARCHAR(20) COMMENT '股票类型',
    gpdm VARCHAR(20) COMMENT '股票代码',
    gpmc VARCHAR(50) COMMENT '股票名称',
    xj VARCHAR(20) COMMENT '现价',
    zdf VARCHAR(20) COMMENT '涨跌幅',
    zd VARCHAR(20) COMMENT '涨跌',
    zs VARCHAR(20) COMMENT '昨收',
    hs VARCHAR(20) COMMENT '换手',
    lb VARCHAR(20) COMMENT '量比',
    zf VARCHAR(20) COMMENT '振幅',
    cje VARCHAR(20) COMMENT '成交额',
    ltg VARCHAR(20) COMMENT '流通股',
    ltsz VARCHAR(20) COMMENT '流通市值',
    syl VARCHAR(20) COMMENT '市盈率',
    sort_order INT COMMENT '排序序号',
    page_num INT COMMENT '页码',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_stock_type (stock_type),
    INDEX idx_page_num (page_num),
    INDEX idx_gpdm (gpdm),
    INDEX idx_sort_order (sort_order),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='股票数据列表表';

-- 7. 定时任务配置表
DROP TABLE IF EXISTS scheduler_config;
CREATE TABLE scheduler_config (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    enabled INT DEFAULT 0 COMMENT '是否启用: 0-禁用, 1-启用',
    stock_type VARCHAR(20) DEFAULT 'all' COMMENT '股票类型: all/hs/ss/cyb/kcb',
    pages INT DEFAULT 1 COMMENT '采集页数',
    hour INT DEFAULT 9 COMMENT '执行小时',
    minute INT DEFAULT 30 COMMENT '执行分钟',
    interval_hours INT DEFAULT 2 COMMENT '执行间隔(小时)',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='定时任务配置表';

-- 8. 财经舆情数据表
DROP TABLE IF EXISTS news_sentiment;
CREATE TABLE news_sentiment (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    news_id VARCHAR(50) COMMENT '新闻ID',
    seq VARCHAR(50) COMMENT '序列号',
    title VARCHAR(300) COMMENT '舆情标题',
    source VARCHAR(50) COMMENT '来源平台: eastmoney/10jqka',
    source_name VARCHAR(50) COMMENT '来源名称',
    digest TEXT COMMENT '内容摘要',
    short_summary VARCHAR(500) COMMENT '短摘要',
    url VARCHAR(500) COMMENT '原文链接',
    app_url VARCHAR(500) COMMENT 'APP链接',
    share_url VARCHAR(500) COMMENT '分享链接',
    pic_url VARCHAR(500) COMMENT '图片链接',
    color VARCHAR(10) COMMENT '颜色标记',
    nature VARCHAR(20) COMMENT '性质',
    field VARCHAR(50) COMMENT '领域/行业',
    stock_info TEXT COMMENT '相关股票JSON',
    tags TEXT COMMENT '标签列表JSON',
    tag_info TEXT COMMENT '标签信息JSON',
    sentiment VARCHAR(10) COMMENT '情感倾向: positive/negative/neutral',
    sentiment_score FLOAT COMMENT '情感得分: -1到1',
    ctime BIGINT COMMENT '创建时间戳',
    rtime BIGINT COMMENT '发布时间戳',
    publish_time DATETIME COMMENT '发布时间(格式化)',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_news_id (news_id),
    INDEX idx_source (source),
    INDEX idx_sentiment (sentiment),
    INDEX idx_publish_time (publish_time),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='财经舆情数据表';

-- 9. 用户表
DROP TABLE IF EXISTS sys_user;
CREATE TABLE sys_user (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    password VARCHAR(255) NOT NULL COMMENT '密码(加密存储)',
    nickname VARCHAR(50) COMMENT '昵称',
    email VARCHAR(100) COMMENT '邮箱',
    phone VARCHAR(20) COMMENT '手机号',
    avatar VARCHAR(500) COMMENT '头像URL',
    status INT DEFAULT 1 COMMENT '状态: 0-禁用, 1-启用',
    last_login_at DATETIME COMMENT '最后登录时间',
    last_login_ip VARCHAR(50) COMMENT '最后登录IP',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_username (username),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统用户表';

-- 插入默认管理员账号 (密码: admin, 使用bcrypt加密)
INSERT INTO sys_user (username, password, nickname, status) VALUES
('admin', '$2b$10$8K1p/a0dR1xqM8K3hQv1aOQJQZQZQZQZQZQZQZQZQZQZQZQZQZQZQZQ', '管理员', 1);

-- 显示创建的表
SHOW TABLES;
