# 企业管理系统部署指南

## 项目简介

基于Python的企业终端故障报修与办公用品申领一体化管理系统

## 部署环境

- Ubuntu 20.04+ 服务器
- Python 3.12
- SQLite (开发环境) / MySQL (生产环境)
- Nginx + Gunicorn

## 部署步骤

### 1. 安装系统依赖

```bash
sudo apt update
sudo apt install python3.12 python3.12-venv python3.12-dev mysql-server nginx
sudo apt install build-essential libmysqlclient-dev
```

### 2. 克隆代码

```bash
git clone https://github.com/King-00077/yunbao.git
cd yunbao/yunbao_system
```

### 3. 创建虚拟环境并安装依赖

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. 配置数据库

#### 开发环境（SQLite，默认配置）

无需修改配置，系统默认使用SQLite数据库。

#### 生产环境（MySQL）

1. 登录MySQL并创建数据库和用户：

```bash
sudo mysql -u root -p
```

```sql
CREATE DATABASE enterprise DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'enterprise'@'localhost' IDENTIFIED BY 'yourpassword';
GRANT ALL PRIVILEGES ON enterprise.* TO 'enterprise'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

2. 修改 `yunbao_system/settings.py` 中的数据库配置：

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'enterprise',
        'USER': 'enterprise',
        'PASSWORD': 'yourpassword',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 5. 初始化数据库

```bash
python manage.py migrate
python init_data.py
```

### 6. 收集静态文件

```bash
python manage.py collectstatic --noinput
```

### 7. 启动Gunicorn服务

```bash
gunicorn --bind 0.0.0.0:8000 yunbao_system.wsgi:application
```

### 8. 配置Nginx

1. 创建Nginx配置文件：

```bash
sudo nano /etc/nginx/sites-available/enterprise-management
```

2. 配置内容：

```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location /static/ {
        alias /home/user/yunbao/yunbao_system/static/;
        expires 30d;
    }
    
    location /media/ {
        alias /home/user/yunbao/yunbao_system/media/;
        expires 30d;
    }
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

3. 启用站点并重启Nginx：

```bash
sudo ln -s /etc/nginx/sites-available/enterprise-management /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 9. 配置Systemd服务（可选）

创建Systemd服务文件，确保服务自动启动：

```bash
sudo nano /etc/systemd/system/enterprise-management.service
```

```ini
[Unit]
Description=Enterprise Management System
After=network.target

[Service]
User=user
Group=www-data
WorkingDirectory=/home/user/yunbao/yunbao_system
ExecStart=/home/user/yunbao/yunbao_system/venv/bin/gunicorn --bind 0.0.0.0:8000 yunbao_system.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
```

启用并启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable enterprise-management
sudo systemctl start enterprise-management
```

## 访问系统

打开浏览器，访问 `http://yourdomain.com` 或 `http://服务器IP`

### 登录账号

- **管理员**：用户名：admin，密码：111111
- **运维人员**：用户名：运维，密码：111111
- **普通用户**：用户名：赵一至赵十，密码：111111

## 部署时间

按照以上步骤，部署过程大约需要30分钟，适合中小企业管理员自行操作，无需专业运维人员。