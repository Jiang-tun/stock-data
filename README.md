# 股票数据分析系统

基于 FastAPI + Vue.js 的股票数据采集、分析与可视化系统。

## 项目概述

本系统提供股票数据采集、财经舆情分析、AI智能问答和数据可视化功能，帮助投资者实时了解市场动态和舆论情绪。

## 技术栈

### 后端
- **框架**: FastAPI + Uvicorn
- **数据库**: MySQL 8.0
- **爬虫**: Requests + BeautifulSoup
- **AI代理**: Ollama ( Gemma2:9b )
- **容器化**: Docker + Docker Compose

### 前端
- **框架**: Vue 3 + Vite
- **UI组件**: Element Plus
- **图表**: ECharts 5
- **状态管理**: Composition API

## 项目结构

```
stock-data/
├── backend/
│   ├── app/
│   │   ├── api/              # API路由
│   │   │   ├── ai.py         # AI智能分析接口
│   │   │   ├── scheduler_api.py  # 定时任务接口
│   │   │   ├── sentiment_api.py  # 舆情分析接口
│   │   │   └── stock.py      # 股票数据接口
│   │   ├── core/             # 核心模块
│   │   │   ├── config.py    # 配置管理
│   │   │   ├── database.py  # 数据库连接
│   │   │   ├── models.py     # 数据模型
│   │   │   └── scheduler.py  # 任务调度器
│   │   ├── services/         # 业务逻辑
│   │   │   ├── ai_agent.py   # AI代理服务
│   │   │   ├── analysis.py   # 数据分析服务
│   │   │   ├── sentiment_crawler.py  # 舆情爬虫
│   │   │   └── stock_crawler.py      # 股票爬虫
│   │   └── main.py           # 应用入口
│   ├── sql/
│   │   └── schema.sql        # 数据库表结构
│   ├── tools/
│   │   └── get_cookie.js     # Cookie获取工具
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── views/            # 页面组件
│   │   │   ├── Dashboard.vue     # 首页数据仪表盘
│   │   │   ├── Analysis.vue      # 数据分析页面
│   │   │   ├── StockList.vue     # 股票列表页面
│   │   │   ├── AiAgent.vue       # AI智能分析页面
│   │   │   └── Profile.vue       # 个人设置页面
│   │   ├── router/
│   │   │   └── index.js      # 路由配置
│   │   ├── App.vue           # 根组件
│   │   └── main.js           # 应用入口
│   ├── dist/                # 构建输出目录
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml        # Docker编排配置
└── README.md
```

## 功能特性

### 1. 数据仪表盘
- 股票总数、上涨/下跌数量统计
- 涨跌幅分布可视化
- 成交额TOP10排行榜
- 爬虫控制面板

### 2. 数据分析
- 股票指数走势（上证指数、深证成指、创业板指、科创50）
- 市盈率分布分析
- 财经舆情分析（正面/负面/中性）
- 点击舆情板块查看详细资讯

### 3. 舆情分析
- 同花顺财经新闻采集
- 基于关键词的情感分析（正面/负面/中性）
- 舆情数据统计与可视化
- 支持按情感类型筛选

### 4. AI智能分析
- 基于 Ollama 的 Gemma2:9b 模型
- 自然语言查询股票数据
- 智能回答投资相关问题

### 5. 股票列表
- 支持按类型筛选（全部/沪市/深市/创业板/科创板）
- 实时价格、涨跌幅、换手率等数据展示
- 分页加载

## 数据库表

| 表名 | 说明 |
|------|------|
| stock_zdf | 涨跌幅数据 |
| stock_cje | 成交额数据 |
| stock_xj | 现价数据 |
| stock_syl | 市盈率数据 |
| stock_single_trend | 单只股票趋势 |
| stock_list | 股票列表 |
| scheduler_config | 定时任务配置 |
| news_sentiment | 财经舆情数据 |

## API接口

### 股票数据
| 接口 | 方法 | 说明 |
|------|------|------|
| /api/zdf | GET | 获取涨跌幅分布数据 |
| /api/cje | GET | 获取成交额TOP10数据 |
| /api/xj | GET | 获取现价TOP10数据 |
| /api/syl | GET | 获取市盈率分布数据 |
| /api/single_trend | GET | 获取单只股票趋势 |
| /api/stock/list | GET | 获取股票列表 |

### 舆情分析
| 接口 | 方法 | 说明 |
|------|------|------|
| /api/sentiment/statistics | GET | 获取舆情统计数据 |
| /api/sentiment/list | GET | 获取舆情列表 |
| /api/sentiment/collect | POST | 采集舆情数据 |

### 其他
| 接口 | 方法 | 说明 |
|------|------|------|
| /api/scheduler/config | GET/PUT | 定时任务配置 |
| /api/ai/chat | POST | AI智能对话 |

## 环境配置

### 后端环境变量 (.env)

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=stock_data

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=gemma2:9b

API_HOST=0.0.0.0
API_PORT=8000

# Cookie JS文件路径
COOKIE_JS_PATH=tools/get_cookie.js
```

## 本地开发

### 后端启动

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

## Docker部署

### 快速部署

```bash
# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f backend
```

### 访问地址

| 服务 | 地址 |
|------|------|
| API文档 | http://localhost:8000/docs |
| 前端页面 | http://localhost:5173 |
| MySQL | localhost:3306 |
| Ollama | http://localhost:11434 |

### 停止服务

```bash
# 停止所有服务（保留数据）
docker-compose down

# 停止并删除数据卷
docker-compose down -v
```

## 前端页面说明

### 1. 首页数据仪表盘 (Dashboard)
系统主页面，展示市场概览数据，包括：
- 股票统计卡片（总数、上涨、下跌）
- 涨跌幅分布饼图
- 成交额TOP10柱状图
- 爬虫控制面板（开始采集、采集舆情、重置）

### 2. 数据分析 (Analysis)
详细的数据分析页面，包含：
- 股票指数走势K线图
- 涨跌幅分布饼图
- 市盈率分布饼图
- 财经舆情分析饼图（可点击查看详情）
- 新闻资讯抽屉（从左侧滑出）

### 3. 股票列表 (StockList)
股票行情列表页面，支持：
- 按市场类型筛选
- 查看股票详细信息
- 分页加载

### 4. AI智能分析 (AiAgent)
基于AI的投资分析助手：
- 自然语言对话
- 股票数据查询
- 市场分析建议

### 5. 个人设置 (Profile)
用户设置页面

## 数据采集

### 手动采集

1. 进入首页数据仪表盘
2. 在爬虫控制面板设置股票类型和页数
3. 点击"开始采集"按钮

### 舆情采集

1. 进入首页数据仪表盘
2. 点击"采集舆情数据"按钮
3. 等待采集完成

### 定时任务

在调度器配置页面可以设置自动采集任务：
- 设置执行时间（小时:分钟）
- 设置执行间隔
- 启用/禁用任务

## 注意事项

1. 首次部署会自动初始化数据库表结构
2. 舆情采集依赖Cookie，建议定期更新
3. AI功能需要Ollama服务支持
4. 建议使用Chrome或Firefox浏览器访问

## License

MIT License