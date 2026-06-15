#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
库存监控程序配置文件
使用前请将敏感信息填入对应位置，或设置环境变量
"""

import os

class Config:
    # 监控目标URL
    MONITOR_URL = os.environ.get('MONITOR_URL', "https://app.vmiss.com/store/us-los-angeles-cn2")
    
    # 登录页面URL
    LOGIN_URL = os.environ.get('LOGIN_URL', "https://app.vmiss.com/login")
    
    # 轮询间隔（秒），默认60秒
    POLL_INTERVAL = int(os.environ.get('POLL_INTERVAL', 60))
    
    # 日志目录
    LOG_DIR = os.environ.get('LOG_DIR', "./logs")
    
    # ========== 登录配置 ==========
    # 从环境变量获取，或在此处填写
    LOGIN_USERNAME = os.environ.get('LOGIN_USERNAME', "")
    LOGIN_PASSWORD = os.environ.get('LOGIN_PASSWORD', "")
    
    # ========== 邮件配置 ==========
    # 收件邮箱
    EMAIL_RECEIVER = os.environ.get('EMAIL_RECEIVER', "")
    
    # SMTP配置
    SMTP_SERVER = os.environ.get('SMTP_SERVER', "smtp.qq.com")
    SMTP_PORT = int(os.environ.get('SMTP_PORT', 465))
    SMTP_USER = os.environ.get('SMTP_USER', "")
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', "")
