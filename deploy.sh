#!/bin/bash
# 琥珀博物馆 Beta 部署脚本
# 用法：./deploy.sh [目标目录]

DEPLOY_TARGET="${1:-/var/www/amber-museum}"
SOURCE_DIR="/root/.openclaw/workspace/projects/amber-museum/site/public"

echo "======================================"
echo "🌐 琥珀博物馆 Beta 部署脚本"
echo "======================================"
echo ""
echo "源目录：$SOURCE_DIR"
echo "目标目录：$DEPLOY_TARGET"
echo ""

# 检查源目录
if [ ! -d "$SOURCE_DIR" ]; then
    echo "❌ 源目录不存在：$SOURCE_DIR"
    exit 1
fi

# 创建目标目录
echo "📁 创建目标目录..."
mkdir -p "$DEPLOY_TARGET"

# 复制文件
echo "📦 复制站点文件..."
cp -r "$SOURCE_DIR"/* "$DEPLOY_TARGET/"

# 设置权限
echo "🔐 设置权限..."
chmod -R 755 "$DEPLOY_TARGET"
chown -R www-data:www-data "$DEPLOY_TARGET" 2>/dev/null || echo "（跳过所有权设置）"

# 创建 Nginx 配置
NGINX_CONFIG="/etc/nginx/sites-available/amber-museum"
echo "📝 创建 Nginx 配置..."
cat > "$NGINX_CONFIG" << 'NGINX_EOF'
server {
    listen 80;
    server_name amber-museum.local;  # 修改为你的域名
    
    root /var/www/amber-museum;
    index index.html;
    
    # 启用 Gzip 压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/json application/xml;
    
    # 静态文件缓存
    location ~* \.(jpg|jpeg|png|gif|ico|css|js|xml|svg)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    
    location / {
        try_files $uri $uri/ =404;
    }
    
    # 错误页面
    error_page 404 /404.html;
    error_page 500 502 503 504 /50x.html;
}
NGINX_CONFIG

echo "✅ Nginx 配置已创建：$NGINX_CONFIG"
echo ""
echo "======================================"
echo "✅ 部署完成！"
echo "======================================"
echo ""
echo "下一步："
echo "1. 修改域名：编辑 $NGINX_CONFIG"
echo "2. 启用站点：ln -s $NGINX_CONFIG /etc/nginx/sites-enabled/"
echo "3. 测试配置：nginx -t"
echo "4. 重启 Nginx：systemctl restart nginx"
echo ""
echo "访问地址：http://amber-museum.local（或你的域名）"
echo ""
