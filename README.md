# 登科阁学习系统

Monorepo workspace for the `登科阁` student learning platform.

## Structure

- `apps/web`: Next.js App Router frontend
- `apps/api`: FastAPI backend
- `packages/contracts`: shared TypeScript contracts

## Run

### Web

```bash
npm install
npm run dev:web
```

### Test helpers

If the machine has multiple Node.js installations, the project scripts prefer a
working Node runtime via `scripts/run-node.ps1`. You can also set
`DENKOGE_NODE` to an explicit `node.exe` path.

```bash
.\scripts\test-all.ps1
npm run typecheck:web
npm run setup:api
npm run test:api
```

### API

默认启动 FastAPI（与生产一致，需本机已安装 Python 依赖）：

```bash
npm run dev:api
```

无 Python 环境时可使用 Node 备用实现（需先 `npm install` 以安装 `jose`）：

```bash
npm run dev:api:node
```

旧版单文件 Python HTTP 演示（可选）：

```bash
python apps/api/dev_server.py
```

手动启动 FastAPI：

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r apps/api/requirements.txt
cd apps/api && uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### PostgreSQL

后端现已支持真实 PostgreSQL 持久化；配置 `DENKOGE_DATABASE_URL` 或 `DATABASE_URL` 后，会优先启用数据库存储。

推荐环境变量：

```bash
DENKOGE_DATABASE_URL=postgresql://postgres:password@127.0.0.1:5432/denkoge
DENKOGE_DB_AUTO_INIT=true
DENKOGE_DB_SEED_SAMPLE_DATA=true
```

说明：

- `DENKOGE_DB_AUTO_INIT=true` 时，服务启动会自动建表。
- `DENKOGE_DB_SEED_SAMPLE_DATA=true` 时，空数据库会自动灌入当前示例题库和演示账号。
- 未配置数据库地址时，会回退到内存仓库，方便本地纯前端联调。

### Docker Compose

根目录已提供 `docker-compose.yml`，可一键拉起：

- `postgres`：PostgreSQL 16
- `api`：FastAPI + LangChain + PostgreSQL store
- `web`：Next.js 生产构建

使用方式：

```bash
cp .env.docker.example .env
docker compose up --build
```

默认访问地址：

- 前端：`http://localhost:3000`
- API：`http://localhost:8000`
- PostgreSQL：`localhost:5432`

容器化说明：

- `web` 构建时会读取 `NEXT_PUBLIC_API_BASE_URL`，本地 compose 默认值是 `http://localhost:8000`。
- `api` 默认通过 `DENKOGE_DATABASE_URL=postgresql://postgres:postgres@postgres:5432/denkoge` 连接 compose 内部数据库服务。
- 首次启动若数据库为空，会按配置自动建表并写入演示数据。

### AI / LangChain

后端 AI 路由已接入 LangChain，默认通过 `langchain-openai` 使用 OpenAI Chat Completions 兼容接口。

可选环境变量：

```bash
DENKOGE_AI_LANGCHAIN_ENABLED=true
DENKOGE_AI_API_KEY=your-api-key
DENKOGE_AI_MODEL=gpt-4.1-mini
DENKOGE_AI_BASE_URL=https://api.openai.com/v1
DENKOGE_AI_TEMPERATURE=0.3
DENKOGE_AI_REQUEST_TIMEOUT=45
DENKOGE_AI_MAX_RETRIES=2
```

说明：

- 未配置 `DENKOGE_AI_API_KEY` 或未安装 LangChain 依赖时，`/ai/generate` 和 `/ai/recommend` 会自动回退到本地示例结果。
- 根据 LangChain `ChatOpenAI` 文档，`base_url` 可用于 OpenAI 兼容接口；如果后续接入特定三方提供商，也可以再替换成对应的 LangChain provider 包。

## Notes

- Frontend default API base: `http://localhost:8000`。开发环境下前端也会自动跟随当前页面主机名，避免 `localhost` / `127.0.0.1` 混用导致登录态丢失。
- 登录/注册现在会先向 `/auth/public-key` 获取 RSA 公钥，再对邮箱和密码做 `RSA-OAEP-256` 加密后提交。
- 若后端是多实例部署，请通过 `DENKOGE_AUTH_TRANSPORT_PRIVATE_KEY` 为所有实例配置同一把 RSA 私钥；未配置时会在单实例启动时自动生成临时密钥。
- 浏览器端加密依赖安全上下文；本地 `localhost` 可直接使用，线上请务必启用 HTTPS。应用层加密不能替代 HTTPS。
- `/health` 现在会返回当前后端使用的是 `memory` 还是 `postgresql`，以及数据库探活状态。
- Next.js 与 API 校验 JWT 时，默认共享开发密钥 `DENKOGE_JWT_SECRET`（未设置时使用内置默认值）；生产环境请为两端配置相同的高强度随机值。
- Example student login: `demo2026@denkoge.cn / Dkg2026!Pass`
- Built-in student/admin roles still remain available for internal login flow, but the homepage no longer displays quick-fill demo entries.
