from selenium import webdriver
import time
import json

# 初始化浏览器
driver = webdriver.Chrome()  # 或者 webdriver.Edge()

# 访问抖音
driver.get("https://www.douyin.com")

# 等待页面加载，或者在此期间手动扫码登录
print("请在浏览器中完成登录...")
time.sleep(60)  # 给予足够的时间进行人工登录操作

# 获取所有 Cookie
cookies = driver.get_cookies()

# 打印或保存 Cookie
print(cookies)

# 也可以将其保存为 JSON 文件以便后续使用
with open('douyin_cookies.json', 'w') as f:
    json.dump(cookies, f)

driver.quit()