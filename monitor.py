#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网页库存监控程序
监控目标：https://app.vmiss.com/store/us-los-angeles-cn2
检测 US.LA.CN2 系列商品库存状态变化，从无货变为有货时发送邮件提醒
支持登录后访问需要认证的页面
"""

import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.text import MIMEText
from email.header import Header
import time
import logging
import os
import sys
from datetime import datetime
from config import Config

# 全局 session 对象，用于保持登录状态
session = requests.Session()

# 清理旧日志文件（保留指定小时内的日志）
def clean_old_logs(hours_to_keep=4):
    """清理指定小时之前的日志文件"""
    log_dir = Config.LOG_DIR
    if not os.path.exists(log_dir):
        return
    
    current_time = time.time()
    hours_in_seconds = hours_to_keep * 60 * 60
    deleted_count = 0
    
    for filename in os.listdir(log_dir):
        if filename.startswith('monitor_') and filename.endswith('.log'):
            file_path = os.path.join(log_dir, filename)
            try:
                file_mtime = os.path.getmtime(file_path)
                if current_time - file_mtime > hours_in_seconds:
                    os.remove(file_path)
                    deleted_count += 1
                    logging.info(f"已清理旧日志文件: {filename}")
            except Exception as e:
                logging.warning(f"清理日志文件 {filename} 失败: {str(e)}")
    
    if deleted_count > 0:
        logging.info(f"共清理 {deleted_count} 个旧日志文件")

# 初始化日志配置
def init_logging():
    log_dir = Config.LOG_DIR
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    log_file = os.path.join(log_dir, f"monitor_{datetime.now().strftime('%Y%m%d')}.log")
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )

# 登录网站
def login():
    """登录网站，保持会话状态"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Referer': 'https://app.vmiss.com/login',
        'Origin': 'https://app.vmiss.com',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    
    try:
        # 先获取登录页面，获取 CSRF token
        response = session.get(Config.LOGIN_URL, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找 CSRF token
        token_input = soup.find('input', {'name': 'token'})
        if not token_input:
            logging.error("未能找到 CSRF token")
            return False
        
        csrf_token = token_input.get('value')
        logging.info(f"获取到 CSRF token: {csrf_token[:10]}...")
        
        # 准备登录数据 - 不包含 rememberme，因为它是 checkbox
        login_data = {
            'token': csrf_token,
            'username': Config.LOGIN_USERNAME,
            'password': Config.LOGIN_PASSWORD
        }
        
        # 发送登录请求
        response = session.post(Config.LOGIN_URL, data=login_data, headers=headers, timeout=30, allow_redirects=False)
        
        # 检查响应
        if response.status_code == 302:
            # 重定向表示登录成功
            location = response.headers.get('Location', '')
            logging.info(f"登录成功，重定向到: {location}")
            # 跟随重定向以确保 session 正确保存 cookies
            session.get(f"https://app.vmiss.com{location}", headers=headers, timeout=30)
            return True
        elif response.status_code == 200:
            # 检查是否包含登录失败的提示
            if 'incorrect' in response.text.lower() or 'invalid' in response.text.lower() or 'error' in response.text.lower():
                logging.error("登录失败，用户名或密码错误")
                return False
            logging.info("登录成功")
            return True
        
        logging.error(f"登录失败，HTTP状态码: {response.status_code}")
        return False
        
    except Exception as e:
        logging.error(f"登录异常: {str(e)}")
        return False

# 发送邮件通知
def send_email(subject, content):
    """发送邮件通知函数"""
    try:
        msg = MIMEText(content, 'html', 'utf-8')
        # QQ邮箱要求From头使用纯邮箱格式
        msg['From'] = Config.SMTP_USER
        msg['To'] = Config.EMAIL_RECEIVER
        msg['Subject'] = Header(subject, 'utf-8')
        
        server = smtplib.SMTP_SSL(Config.SMTP_SERVER, Config.SMTP_PORT)
        server.login(Config.SMTP_USER, Config.SMTP_PASSWORD)
        server.sendmail(Config.SMTP_USER, Config.EMAIL_RECEIVER, msg.as_string())
        server.quit()
        
        logging.info("邮件发送成功")
        return True
    except Exception as e:
        logging.error(f"邮件发送失败: {str(e)}")
        return False

# 获取页面内容（使用已登录的session）
def fetch_page(url, max_retries=3, timeout=30):
    """获取网页内容，带重试机制，使用已登录的session"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Connection': 'keep-alive',
        'Referer': 'https://app.vmiss.com/store/us-los-angeles-cn2',
        'Cache-Control': 'max-age=0'
    }
    
    for attempt in range(max_retries):
        try:
            # 打印当前 session cookies
            cookies_list = [f"{c.name}={c.value}" for c in session.cookies]
            logging.debug(f"Session cookies: {cookies_list}")
            
            response = session.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            # 检查是否被重定向到登录页面（会话过期）
            if '/login' in response.url:
                logging.warning("会话已过期，需要重新登录")
                if login():
                    # 重新获取页面
                    response = session.get(url, headers=headers, timeout=timeout)
                    response.raise_for_status()
                    response.encoding = 'utf-8'
                else:
                    logging.error("重新登录失败")
                    return None
            
            logging.info(f"页面抓取成功，HTTP状态码: {response.status_code}")
            return response.text
        except requests.exceptions.RequestException as e:
            wait_time = (attempt + 1) * 5
            logging.warning(f"第 {attempt + 1} 次请求失败: {str(e)}，{wait_time}秒后重试...")
            time.sleep(wait_time)
    
    logging.error(f"页面抓取失败，已重试 {max_retries} 次")
    return None

# 解析页面，提取US.LA.CN2系列商品库存状态
def parse_page(html_content):
    """解析HTML页面，提取商品库存状态"""
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        
        products = []
        
        # 查找所有 package 容器
        product_cards = soup.find_all('div', class_='package')
        
        logging.info(f"找到 {len(product_cards)} 个 package 容器")
        
        for card in product_cards:
            # 提取商品名称
            name_tag = card.find('h3', class_='package-title')
            
            # 提取价格信息
            price = ''
            # 尝试多种方式提取价格
            price_tag = card.find('div', class_='price')
            if not price_tag:
                price_tag = card.find('span', class_='price')
            if not price_tag:
                price_tag = card.find('span', class_=lambda x: x and 'price' in x.lower())
            
            if price_tag:
                price = price_tag.get_text(strip=True)
            # 如果还是没找到，查找包含"$"的文本
            if not price:
                price_elem = card.find(string=lambda text: text and '$' in text)
                if price_elem:
                    price = price_elem.strip()
            
            # 清理价格格式，提取 $X.XX CAD/month 格式
            if price:
                import re
                # 匹配价格格式：$数字.CAD 或 $数字 CAD 或 数字 CAD
                # 优先匹配 $符号后面的数字
                match = re.search(r'\$(\d+\.?\d*)\s*CAD', price, re.IGNORECASE)
                if not match:
                    # 如果没有$符号，匹配数字+CAD
                    match = re.search(r'(\d+\.?\d*)\s*CAD', price, re.IGNORECASE)
                if match:
                    price = f"${match.group(1)} CAD/月"
            
            # 提取库存状态 - 状态显示在按钮下方的文本中（如"0 Available"）
            stock_status = ''
            # 首先查找包含"Available"的文本
            available_elem = card.find(string=lambda text: text and 'Available' in text)
            if available_elem:
                stock_status = available_elem.strip()
            
            # 如果没找到，尝试获取按钮文本作为备用
            if not stock_status:
                stock_tag = card.find('a', class_='btn-order-now')
                if stock_tag:
                    stock_status = stock_tag.get_text(strip=True)
            
            if name_tag and stock_status:
                product_name = name_tag.get_text(strip=True)
                
                # 只关注US.LA.CN2系列
                if 'US.LA.CN2' in product_name:
                    # "0 Available"表示无货，其他表示有货
                    is_available = '0 Available' not in stock_status
                    products.append({
                        'name': product_name,
                        'price': price,
                        'stock': stock_status,
                        'available': is_available
                    })
        
        logging.info(f"解析到 {len(products)} 个 US.LA.CN2 系列商品")
        return products
    
    except Exception as e:
        logging.error(f"页面解析失败: {str(e)}")
        return None

# 检查库存变化
def check_stock_change(current_products, previous_products):
    """检查库存变化，找出从无货变为有货的商品"""
    if not current_products or not previous_products:
        return []
    
    prev_status = {p['name']: p['available'] for p in previous_products}
    
    changes = []
    for product in current_products:
        prev_available = prev_status.get(product['name'], None)
        if prev_available is not None and prev_available == False and product['available'] == True:
            changes.append(product)
    
    return changes

# 主监控循环
def main():
    init_logging()
    logging.info("=" * 60)
    logging.info("库存监控程序启动")
    logging.info(f"监控目标: {Config.MONITOR_URL}")
    logging.info(f"轮询间隔: {Config.POLL_INTERVAL} 秒")
    logging.info(f"收件邮箱: {Config.EMAIL_RECEIVER}")
    logging.info("=" * 60)
    
    # 首先尝试登录
    if not login():
        logging.error("登录失败，程序退出")
        return
    
    # 启动时清理一次旧日志（保留4小时）
    clean_old_logs(hours_to_keep=4)
    
    previous_products = None
    first_run = True
    last_clean_hour = -1  # 记录上次清理日志的小时
    
    while True:
        try:
            logging.info("开始抓取页面...")
            
            html_content = fetch_page(Config.MONITOR_URL)
            if not html_content:
                logging.warning("页面抓取失败，跳过本轮检查")
                time.sleep(Config.POLL_INTERVAL)
                continue
            
            current_products = parse_page(html_content)
            if not current_products:
                logging.warning("未解析到商品信息，跳过本轮检查")
                time.sleep(Config.POLL_INTERVAL)
                continue
            
            # 打印当前库存状态
            logging.info("当前库存状态:")
            for product in current_products:
                status = "有货" if product['available'] else "无货"
                price = product.get('price', '')
                if price:
                    logging.info(f"  - {product['name']}: {status} ({price})")
                else:
                    logging.info(f"  - {product['name']}: {status} ({product['stock']})")
            
            # 检查库存变化
            if not first_run and previous_products:
                changes = check_stock_change(current_products, previous_products)
                
                if changes:
                    logging.info(f"检测到 {len(changes)} 个商品从无货变为有货！")
                    email_content = "<h2>库存更新通知</h2>\n"
                    email_content += "<p>以下商品已从无货变为有货：</p>\n"
                    email_content += "<ul>\n"
                    for product in changes:
                        price = product.get('price', '')
                        if price:
                            email_content += f"<li><strong>{product['name']}</strong><br/>价格: {price}<br/>状态: {product['stock']}</li>\n"
                        else:
                            email_content += f"<li><strong>{product['name']}</strong><br/>状态: {product['stock']}</li>\n"
                    email_content += "</ul>\n"
                    email_content += f"<p>查看详情: <a href='{Config.MONITOR_URL}'>{Config.MONITOR_URL}</a></p>\n"
                    email_content += f"<p>检测时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>"
                    
                    send_email("【库存提醒】US.LA.CN2 商品有货了！", email_content)
                else:
                    logging.info("库存状态无变化")
            else:
                first_run = False
                logging.info("首次运行，记录初始库存状态")
            
            previous_products = current_products
            
        except Exception as e:
            logging.error(f"监控循环异常: {str(e)}")
            # 尝试重新登录
            login()
        
        # 每4小时清理一次旧日志（保留4小时）
        current_hour = datetime.now().hour
        if last_clean_hour != current_hour or (current_hour % 4 == 0 and last_clean_hour % 4 != 0):
            clean_old_logs(hours_to_keep=4)
            last_clean_hour = current_hour
        
        logging.info(f"等待 {Config.POLL_INTERVAL} 秒后进行下一次检查...")
        time.sleep(Config.POLL_INTERVAL)

if __name__ == "__main__":
    main()
