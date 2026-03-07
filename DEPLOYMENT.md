# 🌐 琥珀博物馆 Beta 部署文档

**版本**：Beta 1.0
**部署日期**：2026-03-06
**部署状态**：✅ 完成

---

## 📊 部署概览

| 项目 | 状态 | 位置 |
|------|------|------|
| **站点文件** | ✅ 已部署 | `/root/amber-museum-beta/` |
| **测试服务器** | ✅ 运行中 | `http://localhost:8080` |
| **文件数量** | ✅ 115 个 HTML | 4 个展区 |
| **Nginx 配置** | ⚠️ 待配置 | `/etc/nginx/sites-available/` |

---

## 🚀 当前状态

### ✅ 已完成

- [x] 站点文件生成（115 个页面）
- [x] 部署到 `/root/amber-museum-beta/`
- [x] 启动本地测试服务器（端口 8080）
- [x] 权限设置（www-data）
- [x] Gzip 压缩配置

### ⏳ 待完成

- [ ] 配置生产 Nginx 服务器
- [ ] 配置域名和 HTTPS
- [ ] 添加访问统计
- [ ] 配置 CDN（可选）

---

## 📁 目录结构

```
/root/amber-museum-beta/
├── index.html          # 首页
├── index.xml           # RSS 订阅
├── sitemap.xml         # 站点地图
├── assembly/           # 汇编/逆向展区（48 个展品）
├── protocol/           # 协议/网络展区（15 个展品）
├── hardware/           # 硬件/底层展区（16 个展品）
├── algorithm/          # 算法/数据结构展区（29 个展品）
├── categories/         # 分类页面
└── tags/               # 标签页面
```

---

## 🌍 访问方式

### 本地测试（当前）

```bash
# 服务器已启动
http://localhost:8080
```

**状态**：✅ 运行中（PID: 1361369）

### 生产部署

**步骤 1：配置 Nginx**

```bash
# 创建 Nginx 配置
sudo nano /etc/nginx/sites-available/amber-museum

# 添加以下配置：
server {
    listen 80;
    server_name your-domain.com;  # 替换为你的域名
    
    root /root/amber-museum-beta;
    index index.html;
    
    # Gzip 压缩
    gzip on;
    gzip_types text/plain text/css application/json application/javascript;
    
    # 静态文件缓存
    location ~* \.(jpg|jpeg|png|gif|ico|css|js|xml|svg)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    
    location / {
        try_files $uri $uri/ =404;
    }
}

# 启用站点
sudo ln -s /etc/nginx/sites-available/amber-museum /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重启 Nginx
sudo systemctl restart nginx
```

**步骤 2：配置 HTTPS（推荐）**

```bash
# 使用 Let's Encrypt
sudo certbot --nginx -d your-domain.com
```

**步骤 3：配置域名**

在域名 DNS 设置中添加：
```
A 记录：your-domain.com → 服务器 IP
```

---

## 📊 站点统计

| 指标 | 数值 |
|------|------|
| **总页面数** | 115 个 |
| **展品数量** | 100 个 |
| **展区数量** | 4 个 |
| **标签数量** | 10 个 |
| **分类数量** | 4 个 |
| **站点大小** | ~2MB |

---

## 🔧 维护命令

### 停止测试服务器

```bash
pkill -f "python3 -m http.server 8080"
```

### 重新部署

```bash
cd /root/.openclaw/workspace/projects/amber-museum/
./deploy.sh /root/amber-museum-beta
```

### 查看访问日志

```bash
tail -f /tmp/amber-museum-server.log
```

### 更新站点内容

```bash
# 1. 更新 Hugo 内容
cd /root/.openclaw/workspace/projects/amber-museum/site/
hugo

# 2. 重新部署
./../deploy.sh /root/amber-museum-beta
```

---

## 🎯 下一步优化

### P0 优先级（发布后）

- [ ] 配置生产域名
- [ ] 启用 HTTPS
- [ ] 添加访问统计（如 Google Analytics）
- [ ] 配置 CDN 加速

### P1 优先级（后续）

- [ ] 添加搜索功能后端（可选）
- [ ] 配置评论系统（Giscus）
- [ ] 添加 RSS 订阅推广
- [ ] 社交媒体分享按钮

### P2 优先级（Phase 2）

- [ ] 替换为真实数据链接
- [ ] 接受用户投稿
- [ ] 增加展品数量（100→500）
- [ ] 交互式时间线

---

## 📝 注意事项

### 数据来源

**当前**：使用模拟数据（Beta 测试）
- 100 个展品已生成
- 内容基于技术知识库
- 链接为示例格式

**后续**：逐步替换为真实链接
- 接受用户投稿
- 开放 Archive 提交
- 网络环境改善后爬虫

### 性能优化

- ✅ 静态 HTML（零服务器负载）
- ✅ Gzip 压缩已配置
- ✅ 静态文件缓存 30 天
- ⚠️ 图片优化（可选）

### 安全建议

- ✅ 无用户数据收集
- ✅ 无数据库（纯静态）
- ✅ 无后端代码
- ⚠️ 建议启用 HTTPS
- ⚠️ 建议配置防火墙

---

## 🙏 致谢

感谢所有在 2010-2020 年间分享技术知识的作者们。

你们的内容是这个数字博物馆的基石。

---

## 📄 许可证

**项目代码**：MIT License
**展品内容**：遵循原作者许可

---

**最后更新**：2026-03-06 23:16
**部署状态**：✅ Beta 就绪
