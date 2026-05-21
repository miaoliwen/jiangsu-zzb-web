# 故障排除指南

## 常见问题及解决方案

### 1. CORS 错误：Failed to fetch

**症状：**
```
TypeError: Failed to fetch
OPTIONS /auth/login HTTP/1.1" 400 Bad Request
```

**原因：**
- 前端使用 `localhost:3000`，但后端 CORS 只允许 `127.0.0.1:3000`
- `localhost` 和 `127.0.0.1` 在浏览器中被视为不同的源

**解决方案：**
已在 `apps/api/app/main.py` 中配置 CORS 同时支持两者：
```python
allow_origins=[
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
```

**验证：**
```bash
# 测试健康检查接口
curl http://127.0.0.1:8000/health
# 应返回: {"status":"ok"}
```

---

### 2. 端口被占用错误

**症状：**
```
WinError 10013: 以一种访问权限不允许的方式做了一个访问套接字的尝试
```

**原因：**
- 端口 3000 或 8000 已被其他进程占用

**解决方案：**

#### 方法 1：查找并停止占用端口的进程
```powershell
# 查找占用端口的进程
netstat -ano | findstr ":8000"
netstat -ano | findstr ":3000"

# 停止进程（替换 PID 为实际进程 ID）
Stop-Process -Id <PID> -Force
```

#### 方法 2：使用不同的端口

**修改后端端口：**
```bash
# 在 apps/api 目录下
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

**修改前端配置：**
```bash
# 创建 apps/web/.env.local
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
```

---

### 3. 视频无法加载

**症状：**
- 首页背景视频不显示
- 控制台显示 "视频加载失败"

**原因：**
- 视频文件路径错误
- 浏览器不支持视频格式
- 视频文件损坏

**解决方案：**

1. **检查视频文件是否存在：**
```powershell
Test-Path "apps/web/public/media/index.mp4"
```

2. **检查视频格式：**
- 确保视频是 MP4 格式
- 编码：H.264
- 音频：AAC

3. **浏览器兼容性：**
- 使用现代浏览器（Chrome、Firefox、Edge）
- 确保浏览器支持 HTML5 video

---

### 4. 图片显示问题

**症状：**
- 图片不显示或显示错误

**解决方案：**

1. **检查图片路径：**
```typescript
// ✅ 正确：使用 Next.js Image 组件
import Image from "next/image";
<Image src="/media/your-logo.png" alt="Logo" width={520} height={200} />

// ❌ 错误：直接使用 img 标签
<img src="/media/your-logo.png" />
```

2. **检查文件是否存在：**
```powershell
Test-Path "apps/web/public/media/your-logo.png"
```

---

### 5. API 请求失败

**症状：**
```
Request failed: 401
Request failed: 500
```

**解决方案：**

1. **检查后端服务状态：**
```bash
curl http://127.0.0.1:8000/health
```

2. **检查认证 Token：**
- 打开浏览器开发者工具 > Application > Cookies
- 检查 `dg_session` cookie 是否存在

3. **清除缓存并重新登录：**
```typescript
// 在浏览器控制台执行
localStorage.clear();
sessionStorage.clear();
location.reload();
```

---

### 6. 依赖安装问题

**症状：**
```
Module not found
Cannot find module
```

**解决方案：**

1. **重新安装依赖：**
```bash
# 删除 node_modules
rm -rf node_modules package-lock.json

# 重新安装
npm install
```

2. **Python 依赖：**
```bash
# 在 apps/api 目录下
pip install -r requirements.txt
```

---

### 7. 性能问题

**症状：**
- 页面加载缓慢
- 白屏时间长

**解决方案：**

1. **检查网络请求：**
- 打开开发者工具 > Network
- 查看哪些资源加载慢

2. **启用缓存：**
```typescript
// 对静态数据启用缓存
const data = await apiRequest<T>("/subjects", { useCache: true });
```

3. **检查 bundle 大小：**
```bash
# 分析 bundle
ANALYZE=true npm run build
```

---

### 8. TypeScript 错误

**症状：**
```
Type error: ...
Property does not exist on type
```

**解决方案：**

1. **重新生成类型：**
```bash
npm run typecheck:web
```

2. **重启 TypeScript 服务器：**
- VS Code: Ctrl+Shift+P > "TypeScript: Restart TS Server"

---

### 9. 开发服务器无响应

**症状：**
- 修改代码后页面不更新
- 热重载不工作

**解决方案：**

1. **重启开发服务器：**
```bash
# 停止服务（Ctrl+C）
# 重新启动
npm run dev:web
npm run dev:api
```

2. **清除 Next.js 缓存：**
```bash
rm -rf apps/web/.next
npm run dev:web
```

---

### 10. 数据库连接问题（未来）

**注意：** 当前使用内存存储，未来迁移到 PostgreSQL 时可能遇到：

**症状：**
```
Connection refused
Database connection failed
```

**解决方案：**

1. **检查数据库服务：**
```bash
# PostgreSQL
pg_isready

# 或检查服务状态
systemctl status postgresql
```

2. **检查连接字符串：**
```bash
# 设置环境变量
export DATABASE_URL="postgresql://user:password@localhost:5432/denkoge"
```

---

## 快速诊断命令

### 检查所有服务状态
```powershell
# 检查端口占用
netstat -ano | findstr ":3000"
netstat -ano | findstr ":8000"

# 测试后端 API
curl http://127.0.0.1:8000/health

# 测试前端
curl http://localhost:3000
```

### 完全重启项目
```bash
# 1. 停止所有进程
# 按 Ctrl+C 或使用 Stop-Process

# 2. 清除缓存
rm -rf apps/web/.next
rm -rf apps/web/node_modules/.cache

# 3. 重新启动
npm run dev:api
npm run dev:web
```

---

## 日志位置

### 开发环境日志
- **前端日志**: 浏览器控制台
- **后端日志**: 终端输出

### 生产环境日志（未来）
- **API 日志**: `/var/log/denkoge/api.log`
- **Web 日志**: `/var/log/denkoge/web.log`
- **错误日志**: `/var/log/denkoge/error.log`

---

## 获取帮助

### 检查文档
- `README.md` - 项目说明
- `architecture-diagram.md` - 架构文档
- `PERFORMANCE_SUMMARY.md` - 性能优化
- `performance-optimization-guide.md` - 详细优化指南

### 调试技巧

1. **启用详细日志：**
```python
# apps/api/app/main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

2. **使用浏览器开发者工具：**
- Network: 查看网络请求
- Console: 查看 JavaScript 错误
- Application: 查看 Cookie 和存储

3. **检查环境变量：**
```bash
# 查看当前环境变量
echo $NEXT_PUBLIC_API_BASE_URL
echo $DENKOGE_JWT_SECRET
```

---

## 预防措施

### 开发最佳实践
1. 定期更新依赖
2. 使用版本控制
3. 编写测试
4. 代码审查
5. 性能监控

### 部署前检查清单
- [ ] 所有测试通过
- [ ] 没有 TypeScript 错误
- [ ] 没有 ESLint 警告
- [ ] 性能指标达标
- [ ] 安全审计通过
- [ ] 环境变量配置正确
- [ ] 数据库迁移完成
- [ ] 备份策略就绪
