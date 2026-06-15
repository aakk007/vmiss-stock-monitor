# 库存监控程序

一个基于 Python 的网页库存监控程序，用于监控 vmiss.com 上 US.LA.CN2 系列商品的库存状态，并在商品从无货变为有货时发送邮件提醒。

## 功能特性

- ✅ 自动登录认证
- ✅ 定时轮询库存状态（默认60秒）
- ✅ 解析商品名称、价格和库存状态
- ✅ 仅在库存状态变化时发送邮件提醒
- ✅ 日志自动清理（保留4小时）
- ✅ 支持环境变量配置（安全）
- ✅ 支持 systemd 后台运行

## 技术栈

- Python 3.8+
- requests（HTTP请求）
- BeautifulSoup4（HTML解析）
- smtplib（邮件发送）

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd <project-folder>
```

### 2. 创建虚拟环境

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制示例配置文件并填写实际值：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
# 登录配置
LOGIN_USERNAME=your_email@example.com
LOGIN_PASSWORD=your_password

# 邮件配置
EMAIL_RECEIVER=receiver@example.com
SMTP_USER=your_email@example.com
SMTP_PASSWORD=your_smtp_password
```

### 5. 运行程序

```bash
python monitor.py
```

## 后台运行

### 使用 nohup

```bash
nohup python monitor.py > monitor.log 2>&1 &
```

### 使用 systemd（推荐）

```bash
# 复制服务配置文件
sudo cp vmiss-monitor.service /etc/systemd/system/

# 编辑服务文件，修改路径
sudo nano /etc/systemd/system/vmiss-monitor.service

# 启用并启动服务
sudo systemctl daemon-reload
sudo systemctl enable vmiss-monitor
sudo systemctl start vmiss-monitor

# 查看状态
sudo systemctl status vmiss-monitor
```

## 操作命令

```bash
# 查看运行状态
ps aux | grep monitor.py

# 查看日志
tail -f logs/monitor_*.log

# 停止监控
pkill -f "python monitor.py"

# 重启服务（systemd）
sudo systemctl restart vmiss-monitor
```

## 文件结构

```
├── monitor.py          # 主监控程序
├── config.py           # 配置文件
├── requirements.txt    # 依赖列表
├── .env.example        # 环境变量配置示例
├── .gitignore          # Git忽略配置
├── vmiss-monitor.service  # systemd服务配置
└── README.md           # 项目说明
```

## 配置说明

| 环境变量 | 说明 | 默认值 |
|---------|------|--------|
| MONITOR_URL | 监控目标URL | https://app.vmiss.com/store/us-los-angeles-cn2 |
| LOGIN_URL | 登录页面URL | https://app.vmiss.com/login |
| POLL_INTERVAL | 轮询间隔（秒） | 60 |
| LOG_DIR | 日志目录 | ./logs |
| LOGIN_USERNAME | 登录邮箱 | - |
| LOGIN_PASSWORD | 登录密码 | - |
| EMAIL_RECEIVER | 收件邮箱 | - |
| SMTP_SERVER | SMTP服务器 | smtp.qq.com |
| SMTP_PORT | SMTP端口 | 465 |
| SMTP_USER | SMTP用户名 | - |
| SMTP_PASSWORD | SMTP密码/授权码 | - |

## 注意事项

1. 请确保已正确配置环境变量，敏感信息不要提交到版本控制
2. QQ邮箱需要开启SMTP服务并获取授权码
3. 建议使用 systemd 方式运行以确保程序稳定运行
4. 日志文件每4小时自动清理一次

## 许可证

MIT License
