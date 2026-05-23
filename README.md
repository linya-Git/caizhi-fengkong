# 财智风控 v0.1.0

广东财经大学双百工程实践项目 - 金融风险智能评估平台

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | FastAPI + SQLAlchemy 2.0 (async) + SQLite |
| 前端 | Vue 3 + TypeScript + Tailwind CSS + ECharts |
| AI | Ollama（本地）+ DeepSeek API（云端）双引擎，SSE 流式输出 |
| 认证 | JWT（Access Token + Refresh Token） |
| 打包 | PyInstaller 单文件 exe |

## 快速开始

### 方式一：桌面版（推荐）

```bash
# 安装依赖
pip install -r backend/requirements.txt

# 构建前端
cd frontend && npm install && npm run build && cd ..

# 启动
python desktop_app.py
```

双击 `启动财智风控.bat` 也可直接启动。

### 方式二：Docker 部署

```bash
docker compose up -d
# 访问 http://localhost
```

## AI 配置

复制 `api_key.txt.example` 为 `api_key.txt`，填入 DeepSeek API Key。

本地 Ollama 优先，不可用时自动降级 DeepSeek API。

## 功能

- 用户注册登录（JWT 认证）
- 6 维度风险评估问卷 + 实时预览
- AI 报告自动生成 + 雷达图/饼图可视化
- AI 对话（SSE 流式 + 历史记录 + 对话管理）
- 评估报告历史管理
- 深色模式 / 字体设置
- 原生桌面窗口（Edge App 模式）

## 项目结构

```
├── desktop_app.py          # 桌面入口
├── 启动财智风控.bat         # 一键启动脚本
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI 入口
│   │   ├── config.py        # 配置
│   │   ├── models/          # ORM（User, Assessment, ChatMessage）
│   │   ├── routers/         # API（auth, assess, report, chat）
│   │   ├── services/        # 业务逻辑（JWT, 评分, AI）
│   │   └── repositories/    # 数据访问
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── views/           # 8 个页面组件
│       ├── stores/          # Pinia 状态管理
│       └── router/          # Vue Router
└── build.spec               # PyInstaller 打包配置
```
