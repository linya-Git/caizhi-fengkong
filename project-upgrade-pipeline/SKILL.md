---
name: project-upgrade-pipeline
description: |
  将简陋的 Python Web 项目升级为现代全栈架构，并演进到桌面应用或 Docker 部署。
  触发场景：用户要求"升级项目""变得高级""做成软件""docker部署""打包exe""重构"。
  涵盖：Flask→FastAPI 迁移、Vue 3 + Tailwind 前端、Docker Compose 编排、PyInstaller 打包、
  国内网络加速配置、AI API 集成、Git 版本管理。
---

# 项目升级流水线

将简陋的 Python Web 项目（Flask 单文件、JSON 存储、原生 HTML）升级为现代全栈架构，
最终交付桌面 exe 或 Docker 部署。本技能总结了中国网络环境下的全套工程实践。

## 阶段一：后端架构升级（Flask → FastAPI）

### 分层结构
```
backend/app/
├── main.py           # FastAPI 入口 + lifespan 生命周期
├── config.py         # pydantic-settings 环境变量
├── database.py       # SQLAlchemy async engine
├── models/           # ORM 模型（User, Assessment, ChatMessage）
├── schemas/          # Pydantic 请求/响应模型
├── routers/          # API 路由层（auth, assess, report, chat）
├── services/         # 业务逻辑（auth_service, risk_service, ai_service）
├── repositories/     # 数据访问层（user_repo, assessment_repo, chat_repo）
└── middleware/       # 异常处理
```

### 关键决策
- **SQLite vs PostgreSQL**：桌面版用 SQLite（零配置），服务器版用 PostgreSQL
- **认证**：JWT（Access + Refresh Token）替代 Session
- **前端静态文件**：FastAPI 直接服务 Vue 构建产物（`frontend/dist/`）

### 数据库适配
SQLite 用 Integer 主键（`autoincrement=True`），不用 UUID。
```python
# models/user.py
id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
```

## 阶段二：前端现代化（原生 HTML → Vue 3 + Tailwind）

### 技术栈
- Vue 3 + TypeScript（Composition API）
- Tailwind CSS（深色模式 `dark:` 前缀）
- Pinia 状态管理
- Vue Router（hash 模式，兼容桌面应用）
- ECharts + vue-echarts（图表）
- axios（HTTP 客户端）

### 关键配置
`vite.config.ts` 设置 `base: './'` 确保构建产物的相对路径。
Router 使用 `createWebHashHistory()` 避免服务器端路由问题。

### 构建
```bash
# 国内环境
cd frontend
npm install --registry=https://registry.npmmirror.com
npm run build
```

## 阶段三：AI 双引擎容错

核心模式：**本地优先 → 云端兜底 → 离线降级**

```python
async def _call_ai(prompt, system=""):
    try:
        return await _call_ollama(prompt, system)  # 1. 本地
    except Exception:
        try:
            return await _call_deepseek(prompt, system)  # 2. 云端
        except Exception:
            return "错误提示"  # 3. 兜底
```

### DeepSeek API 集成
- 端点：`https://api.deepseek.com/v1/chat/completions`
- 模型：`deepseek-chat`
- 流式：SSE 格式，每行 `data: {...}`，结束标志 `data: [DONE]`
- API Key：从 exe 同级 `api_key.txt` 读取

### 流式输出
使用 `httpx.AsyncClient.stream()` + `aiter_lines()` 逐行解析。
SSE 响应加 header：`Cache-Control: no-cache`。

## 阶段四：桌面应用

### pywebview 不可用的替代方案
在中国网络环境下，`pywebview` 依赖的 `pythonnet` 构建时需要下载 NuGet 包，
通常会被墙。替代方案：

**Edge App 模式（推荐）**：
```python
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
subprocess.Popen([edge, f"--app={url}", "--new-window"])
```
效果：原生窗口，无地址栏、工具栏，Windows 10/11 自带，零依赖。

### 桌面启动器模式
```python
# desktop_app.py
# 1. 线程启动 FastAPI（host="0.0.0.0", 固定端口）
# 2. 轮询等待就绪
# 3. 打开 Edge App 窗口
# 4. 主线程阻塞等待
```

## 阶段五：PyInstaller 打包

### 常见坑

**1. `ModuleNotFoundError: No module named 'pydantic_settings'`**
→ 加入 `hiddenimports=['pydantic_settings']`

**2. 打包后窗口一闪消失**
→ `build.spec` 先设 `console=True` 调试，看到报错后改 `console=False`

**3. frozen 路径问题**
```python
if getattr(sys, 'frozen', False):
    base = os.path.dirname(sys.executable)  # exe 同级目录
else:
    base = os.path.dirname(os.path.abspath(__file__))  # 源码目录
```

**4. pydantic-settings 读 .env 崩溃**
→ 去掉 `model_config = {"env_file": ".env"}`，改用硬编码默认值

### 必要 hidden imports
```python
hiddenimports=[
    'uvicorn.loops.auto',
    'uvicorn.protocols.http.auto',
    'uvicorn.protocols.websockets.auto',
    'uvicorn.lifespan.on',
    'sqlalchemy',
    'aiosqlite',
    'passlib.handlers.bcrypt',
    'sse_starlette',
    'pydantic_settings',
    'httpx',
]
```

## 阶段六：Docker 部署

### docker-compose.yml
- `name: caizhi-fengkong`（显式命名，避免中文路径问题）
- 去掉 `version: "3.8"`（新版 Docker Compose 已废弃）
- PostgreSQL 加 `healthcheck`，backend 用 `condition: service_healthy` 依赖

### 国内 Docker 加速
Docker Desktop → Settings → Docker Engine，添加：
```json
{
  "registry-mirrors": [
    "https://docker.1ms.run",
    "https://docker.m.daocloud.io"
  ]
}
```

### Dockerfile 加速
```dockerfile
# apt 源
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources

# pip 源
RUN pip install -i https://mirrors.aliyun.com/pypi/simple/ --no-cache-dir -r requirements.txt

# npm 源（在 Dockerfile.build 中）
RUN npm install --registry=https://registry.npmmirror.com
```

## 阶段七：Git 版本管理

### 初始化
```bash
git init
git add -A
git commit -m "v0.1.0 - 首次发布"
git tag v0.1.0
```

### 隐私保护
**.gitignore 必加**：
```
api_key.txt        # API Key
*.docx             # 含个人信息的文档
data.db            # 数据库
build/ dist/*.exe  # 构建产物
.venv/ __pycache__/
```

用 `api_key.txt.example` 作为模板文件上传。

### 推送
```bash
git remote add origin https://github.com/用户名/仓库名.git
git push -u origin master --tags
```

## 内网穿透（花生壳）

固定端口 → 绑定 `0.0.0.0` → 花生壳映射内网端口到外网域名。

```python
# 改为固定端口
uvicorn.run("app.main:app", host="0.0.0.0", port=8520)
```

## edit 工具注意事项

调用 `edit` 工具时，`path` 参数必须放在调用层级，不能放在 `edits` 数组元素内：

```
# ✅ 正确
edit(path="...", edits=[{"oldText":"...", "newText":"..."}])

# ❌ 错误
edit(edits=[{"path":"...", "oldText":"...", "newText":"..."}])
```

## 版本号规范

- `v0.1.0` → `v0.2.0`：新功能
- `v0.1.0` → `v0.1.1`：Bug 修复
- `v0.1.0` → `v1.0.0`：完整可交付版本
