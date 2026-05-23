# 财智风控 v2.0.0

广东财经大学双百工程实践项目 - 金融风险智能评估平台

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | FastAPI + SQLAlchemy 2.0 (async) + PostgreSQL 15 |
| 前端 | Vue 3 + TypeScript + Tailwind CSS + ECharts |
| AI | DeepSeek-R1 7B (Ollama 本地部署) + SSE 流式 |
| 部署 | Docker Compose 一键编排 |
| 认证 | JWT (Access + Refresh Token) |

## 快速开始

### 前提

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) 已安装并启动
- [Ollama](https://ollama.com/download) 已安装并拉取模型

```bash
# 拉取 AI 模型（仅首次）
ollama pull deepseek-r1:7b
```

### 启动

```bash
cd 财智风控/项目代码
docker compose up -d
```

访问 http://localhost 即可使用。

## API 文档

后端启动后访问 http://localhost:8000/docs 查看完整的 OpenAPI 文档。

## 项目结构

```
├── docker-compose.yml       # 一键编排
├── backend/
│   ├── Dockerfile
│   ├── app/
│   │   ├── main.py          # FastAPI 入口
│   │   ├── config.py        # 环境配置
│   │   ├── database.py      # 数据库连接
│   │   ├── models/          # ORM 模型
│   │   ├── schemas/         # Pydantic 校验
│   │   ├── routers/         # API 路由
│   │   ├── services/        # 业务逻辑
│   │   ├── repositories/    # 数据访问
│   │   └── middleware/      # 异常处理
│   └── alembic/             # 数据库迁移
├── frontend/
│   ├── Dockerfile
│   └── src/
│       ├── views/           # 页面组件
│       ├── components/      # 通用组件
│       ├── stores/          # Pinia 状态
│       ├── router/          # Vue Router
│       └── api/             # 接口封装
└── nginx/
    └── nginx.conf           # 生产反向代理
```
