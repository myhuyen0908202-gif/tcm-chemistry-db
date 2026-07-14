# 中药复方煎煮化学反应数据库 (TCM Decoction Chemistry Database)

一个面向中药复方煎煮过程的化学成分-化学反应-药理活性数据库网站。记录并展示单味药材或复方在煎煮过程中发生的具体化学反应，以及这些反应涉及的成分变化、新生成产物、对应的药理活性与分子靶点。

## 技术栈

- **后端**: Python 3.12 + FastAPI
- **数据库**: SQLite (SQLAlchemy ORM)
- **前端**: Jinja2 模板 + Bootstrap 5.3
- **化学结构渲染**: SmilesDrawer.js
- **公式渲染**: KaTeX
- **网络图**: D3.js
- **部署**: Docker Compose + Nginx

## 快速开始

### 方式一: Docker Compose (推荐)

```bash
cd tcm-database
docker-compose up --build -d
# 访问 http://localhost:8080
```

### 方式二: 本地运行

```bash
# 1. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 2. 安装依赖
pip install -r requirements.txt

# 3. 初始化数据库并填充样例数据
python -m data.seed_data

# 4. 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
# 访问 http://localhost:8000
```

## 默认管理员账户

| 用户名 | 密码 | 角色 |
|--------|------|------|
| `admin` | `admin123` | 管理员 |
| `editor` | `editor123` | 编辑者 |

**生产环境请立即修改默认密码!**

## 功能概览

### 公开页面
- **首页** (`/`) — 数据库统计、最新反应、快速搜索
- **药材浏览** (`/herbs`) — 药材列表与详情
- **化合物浏览** (`/compounds`) — 化合物列表、结构式渲染（SMILES→2D）
- **反应浏览** (`/reactions`) — 反应列表、LaTeX 方程式渲染
- **复方浏览** (`/formulas`) — 复方列表、D3.js 反应网络图
- **靶点浏览** (`/targets`) — 靶点列表与关联化合物
- **搜索** (`/search`) — 全文模糊搜索，支持按实体类型筛选

### 管理后台 (`/admin`)
- CRUD 操作（药材、化合物、反应、复方、靶点、活性、工艺）
- CSV/JSON 批量导入
- 数据变更日志（审计追踪）
- CSV 导出

### REST API (`/api/v1`)
- `GET /api/v1/herbs` — 药材列表（分页+搜索）
- `GET /api/v1/compounds` — 化合物列表（分页+搜索+药材筛选）
- `GET /api/v1/reactions` — 反应列表（分页+类型/药材/化合物筛选）
- `GET /api/v1/activities` — 活性数据
- `GET /api/v1/targets` — 靶点数据
- `GET /api/v1/formulas` — 复方数据

## 项目结构

```
tcm-database/
├── app/
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # 配置
│   ├── database.py          # 数据库连接
│   ├── models.py            # SQLAlchemy ORM 模型
│   ├── schemas.py           # Pydantic 校验
│   ├── auth.py              # 认证模块
│   ├── seed.py              # 自动种子数据入口
│   ├── routes/
│   │   ├── main_routes.py   # 首页、搜索
│   │   ├── herbs.py
│   │   ├── compounds.py
│   │   ├── reactions.py
│   │   ├── formulas.py
│   │   ├── targets.py
│   │   ├── admin.py         # 管理后台 CRUD
│   │   └── api.py           # REST API
│   ├── templates/           # Jinja2 模板
│   └── static/              # CSS, JS
├── data/
│   └── seed_data.py         # 样例数据
├── docker-compose.yml
├── Dockerfile
├── nginx.conf
├── requirements.txt
└── README.md
```

## 如何添加新数据

### 方式一: 通过管理后台
1. 登录 `/admin` → 选择目标实体 → 点击"新增"

### 方式二: 批量导入 CSV
1. 登录 `/admin` → 点击"批量导入"
2. 选择目标实体，上传 CSV（第一行为列名）
3. CSV 模板可在导入页面查看

### 方式三: 通过 REST API
```bash
curl -X GET "http://localhost:8000/api/v1/compounds?search=黄芩&limit=10"
```

## 数据库备份

```bash
# SQLite 数据库是单个文件，直接复制即可
cp tcm.db tcm_backup_$(date +%Y%m%d).db

# 或导出为 SQL
sqlite3 tcm.db .dump > backup_$(date +%Y%m%d).sql
```

## 服务器部署 (Ubuntu 22.04)

```bash
# 1. 安装依赖
sudo apt update && sudo apt install python3.12 python3.12-venv nginx -y

# 2. 克隆项目
cd /opt
git clone <repo-url> tcm-database
cd tcm-database

# 3. 创建虚拟环境
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. 初始化数据
python -m data.seed_data

# 5. 配置 systemd 服务
sudo tee /etc/systemd/system/tcm.service << 'EOF'
[Unit]
Description=TCM Database
After=network.target

[Service]
User=www-data
WorkingDirectory=/opt/tcm-database
ExecStart=/opt/tcm-database/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# 6. 启动服务
sudo systemctl enable --now tcm

# 7. 配置 Nginx 反向代理
sudo cp nginx.conf /etc/nginx/sites-available/tcm
sudo ln -s /etc/nginx/sites-available/tcm /etc/nginx/sites-enabled/
sudo systemctl reload nginx
```

## 数据模型

核心实体: Herb → Compound (M:N) → ChemicalReaction (M:N) → Activity/Target → Formula (M:N)

关键设计:
- 化学反应是核心实体，记录反应物、产物、条件、证据等级
- 证据等级: experimental（实验观察）/ computational（计算推断）/ review（综述）
- 反应类型: 酸碱 / 氧化还原 / 水解 / 取代 / 络合 / 沉淀 / 其他
- 所有修改操作均记录在 AuditLog 表中

## 许可证

MIT
