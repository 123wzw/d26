# 天文观测数据平台

一个完整的天文观测数据处理平台，支持FITS格式数据上传、存储、查询和实时可视化。

## 功能特性

### 后端
- **RESTful API**: 数据上传、查询、管理接口
- **FITS文件处理**: 使用astropy解析天文FITS格式文件
- **PostgreSQL存储**: 观测元数据持久化存储
- **MinIO对象存储**: 原始FITS文件对象存储
- **WebSocket实时推送**: 新观测数据实时推送到前端

### 前端
- **Vue3 + Element Plus**: 现代化响应式界面
- **ECharts可视化**:
  - 星体轨迹散点图（赤经/赤纬）
  - 光谱强度热力图
  - 光谱强度趋势折线图
- **实时数据接收**: WebSocket实时接收新观测数据
- **历史数据查询**: 按时间范围、星体名称筛选

## 项目结构

```
d26/
├── backend/                 # 后端Flask应用
│   ├── app/
│   │   ├── api/            # API路由
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 业务服务
│   │   └── utils/          # 工具函数
│   ├── config.py           # 配置文件
│   ├── run.py              # 启动脚本
│   └── requirements.txt    # Python依赖
└── frontend/               # 前端Vue3应用
    ├── src/
    │   ├── components/     # 可视化组件
    │   ├── utils/          # API和WebSocket工具
    │   ├── App.vue         # 主应用
    │   └── main.js         # 入口文件
    ├── vite.config.js      # Vite配置
    └── package.json        # Node依赖
```

## 环境要求

- Python 3.9+
- Node.js 16+
- PostgreSQL 13+
- MinIO Server

## 安装与运行

### 1. 后端安装

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置环境变量

编辑 `.env` 文件配置数据库和MinIO连接：

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=astronomy_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
```

### 3. 启动后端

```bash
cd backend
python run.py
```

后端将在 `http://localhost:5000` 启动

### 4. 前端安装

```bash
cd frontend
npm install
```

### 5. 启动前端

```bash
cd frontend
npm run dev
```

前端将在 `http://localhost:5173` 启动

## API接口

### 观测数据
- `POST /api/observations` - 上传FITS文件
- `GET /api/observations` - 查询观测数据（支持分页和筛选）
- `GET /api/observations/:id` - 获取单条观测详情
- `POST /api/observations/generate-mock` - 生成模拟数据

### 其他
- `GET /api/stars` - 获取所有星体列表
- `GET /api/health` - 健康检查

## 使用说明

1. 确保PostgreSQL和MinIO服务正在运行
2. 启动后端和前端
3. 在浏览器中打开 `http://localhost:5173`
4. 点击"生成模拟数据"按钮创建测试数据
5. 使用查询面板按时间或星体名称筛选数据
6. 观察实时数据推送和图表更新

## 技术栈

**后端**
- Flask 3.0
- Flask-SQLAlchemy
- Flask-SocketIO
- psycopg2-binary
- minio
- astropy

**前端**
- Vue 3
- Vite
- ECharts 5
- Element Plus
- Socket.IO Client
- Axios
