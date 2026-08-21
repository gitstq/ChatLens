# 示例对话记录（Markdown 格式）

## 技术讨论：Docker 容器化部署

**用户**: 我想把一个 Node.js 应用 Docker 化，有什么最佳实践吗？

**助手**: 当然！Docker 化 Node.js 应用的最佳实践包括：

1. **使用多阶段构建** - 减小最终镜像体积
2. **选择合适的基础镜像** - 推荐 alpine 或 slim 版本
3. **不要以 root 运行** - 创建非特权用户
4. **利用层缓存** - 先复制 package.json 再复制源码
5. **健康检查** - 配置 HEALTHCHECK

```dockerfile
# 构建阶段
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

# 运行阶段
FROM node:20-alpine
WORKDIR /app
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
COPY --from=builder /app/node_modules ./node_modules
COPY . .
USER appuser
EXPOSE 3000
HEALTHCHECK --interval=30s CMD node healthcheck.js
CMD ["node", "server.js"]
```

**用户**: 多阶段构建确实很有用。那 docker-compose 呢？如何编排多个服务？

**助手**: docker-compose 适合定义和运行多容器应用。典型的 Web 应用栈包括：

- **web** - 应用服务
- **db** - 数据库（PostgreSQL/MySQL）
- **redis** - 缓存
- **nginx** - 反向代理

关键配置项：depends_on（依赖顺序）、volumes（数据持久化）、networks（网络隔离）、environment（环境变量）。
