import os
import time
import subprocess
import datetime
import random
import re

# ================= 配置区域 =================
PACKAGE_NAME = "com.ss.android.ugc.aweme"
VERSION_LABEL = "v35.0.0"

# 目标采集数量
TARGET_COUNT = 400
START_INDEX = 1  # 接在这个编号后面

# 阈值设置
MIN_FILE_SIZE_KB = 1000  # 低于 1MB (1000KB) 视为失败，自动重抓
DURATION = 60  # 每次采集时长
SAVE_DIR = "./datasets/raw_pcap/"


# ===========================================

def adb_shell(cmd):
    result = subprocess.run(f"adb shell {cmd}", shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return result.stdout.decode('utf-8').strip()


def get_active_interface():
    """🌟 核心升级：自动寻找当前正在跑流量的网卡"""
    # 方法：查询路由表，看 default 走的是哪个网卡
    try:
        route_info = adb_shell("ip route list table 0")
        # 寻找 default via ... dev [interface]
        match = re.search(r'default via .+ dev (\S+)', route_info)
        if match:
            iface = match.group(1)
            print(f"[*] 自动检测到活跃网卡: {iface}")
            return iface
    except:
        pass

    print("[!] 无法检测网卡，回退默认 wlan0")
    return "wlan0"


def check_screen_on():
    """确保屏幕是亮着的，防止休眠断网"""
    dump = adb_shell("dumpsys window policy")
    if "mInputRestricted=true" in dump or "screenState=OFF" in dump:
        print("[!] 屏幕已关闭，正在唤醒...")
        adb_shell("input keyevent 26")  # Power key
        adb_shell("input swipe 500 1500 500 500")  # 解锁


def start_app_clean():
    # 强制杀掉 App 和 tcpdump
    adb_shell(f"am force-stop {PACKAGE_NAME}")
    adb_shell("su -c 'pkill -9 tcpdump'")
    time.sleep(1)

    # 启动
    adb_shell(f"monkey -p {PACKAGE_NAME} -c android.intent.category.LAUNCHER 1")

    # 🌟 智能等待：不仅仅是 sleep，而是稍微滑两下确保加载
    time.sleep(5)
    adb_shell("input swipe 500 1500 500 500 200")  # 预滑动唤醒网络
    time.sleep(5)


def simulate_behavior(duration):
    end_time = time.time() + duration
    print(f"[*] 开始采集 (目标 {duration}s)...")

    while time.time() < end_time:
        # 随机滑动操作
        x = 500 + random.randint(-50, 50)
        adb_shell(f"input swipe {x} 1500 {x} 500 {random.randint(200, 300)}")

        # 随机观看时长
        time.sleep(random.uniform(3.0, 6.0))


def get_file_size_kb(filepath):
    if os.path.exists(filepath):
        return os.path.getsize(filepath) / 1024
    return 0


def run_smart_cycle(index, interface):
    filename = f"{PACKAGE_NAME}_{VERSION_LABEL}_{index:03d}.pcap"
    remote_path = f"/sdcard/temp_smart.pcap"
    local_path = os.path.join(SAVE_DIR, filename)

    print(f"\n=== 正在处理第 {index} 条数据 ===")

    # 1. 唤醒屏幕 & 启动 App
    check_screen_on()
    start_app_clean()

    # 2. 启动抓包 (使用自动检测到的网卡)
    print(f"[*] 启动抓包 (Interface: {interface})")
    subprocess.Popen(
        f"adb shell \"su -c 'tcpdump -i {interface} -s 0 -w {remote_path}'\"",
        shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )

    # 3. 模拟操作
    simulate_behavior(DURATION)

    # 4. 停止抓包
    adb_shell("su -c 'pkill tcpdump'")
    time.sleep(1)  # 等待写入

    # 5. 导出并检查
    subprocess.run(f"adb pull {remote_path} {local_path}", shell=True, stdout=subprocess.DEVNULL)
    adb_shell(f"rm {remote_path}")

    # 6. 🌟 关键判断：如果不合格，返回 False，要求重抓
    size_kb = get_file_size_kb(local_path)
    if size_kb < MIN_FILE_SIZE_KB:
        print(f"❌ 失败！文件仅 {size_kb:.1f} KB (小于 {MIN_FILE_SIZE_KB} KB)")
        print("   -> 可能是网络卡顿或 App 未加载视频")
        print("   -> 🗑️ 删除废弃文件，准备重试...")
        if os.path.exists(local_path):
            os.remove(local_path)
        return False
    else:
        print(f"✅ 成功！文件大小: {size_kb / 1024:.2f} MB")
        return True


if __name__ == "__main__":
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)

    # 1. 获取网卡 (只检测一次)
    active_iface = get_active_interface()

    current_idx = START_INDEX
    success_count = 0

    print(f"🚀 智能采集开始 | 目标: {TARGET_COUNT} 条有效数据")

    while success_count < TARGET_COUNT:
        # 尝试采集
        is_success = run_smart_cycle(current_idx, active_iface)

        if is_success:
            success_count += 1
            current_idx += 1
            print(f"📊 进度: {success_count}/{TARGET_COUNT} 完成")
            print(time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))
            # 成功后休息一下
            time.sleep(random.uniform(2, 4))
        else:
            # 失败了，休息久一点让网络恢复，且不增加 current_idx (重用同一个编号)
            print("💤 失败冷却 5 秒...")
            time.sleep(5)
            # 这里的 current_idx 不变，下一次循环会覆盖重抓