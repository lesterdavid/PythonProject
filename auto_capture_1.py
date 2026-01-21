import os
import time
import subprocess
import datetime
import random  # 🌟 新增：随机数模块

# ================= 进阶配置区域 =================
PACKAGE_NAME = "com.ss.android.ugc.aweme"  # 请确认你的包名
VERSION_LABEL = "v33.0.0"  # ⚠️ 记得每次换版本都要改这里！

# 🎯 目标：冲击 500 条！
# 如果你之前跑了 100 条，可以设置 START_INDEX = 101，继续往后抓
START_INDEX = 127
TOTAL_NEW_TRACES = 200  # 这次想抓多少条

# ⏱️ 随机时长配置
MIN_DURATION = 50  # 每条数据最少抓 50 秒
MAX_DURATION = 70  # 每条数据最多抓 70 秒

SAVE_DIR = "./datasets/raw_pcap/"


# ===============================================

def adb_shell(cmd):
    subprocess.run(f"adb shell {cmd}", shell=True)


def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)


def start_app():
    print(f"[*] 启动 App: {PACKAGE_NAME}")
    adb_shell(f"am force-stop {PACKAGE_NAME}")
    time.sleep(1)
    adb_shell(f"monkey -p {PACKAGE_NAME} -c android.intent.category.LAUNCHER 1")
    # 随机等待 5-10 秒，模拟不同的冷启动加载时间
    wait_load = random.uniform(5, 10)
    time.sleep(wait_load)


def simulate_user_behavior(duration):
    end_time = time.time() + duration
    print(f"[*] 模拟人类操作 (约 {duration}s)...")

    while time.time() < end_time:
        # 🌟 随机滑动参数
        # X轴微调：模拟手指没按准
        x_start = 500 + random.randint(-50, 50)
        x_end = 500 + random.randint(-50, 50)
        # 速度微调：150ms - 400ms 之间
        swipe_duration = random.randint(150, 400)

        cmd = f"input swipe {x_start} 1500 {x_end} 500 {swipe_duration}"
        adb_shell(cmd)

        # 🌟 关键：随机观看时长 (2秒 到 7秒 之间)
        # 模拟“喜欢”或“划走”
        watch_time = random.uniform(2.0, 7.0)
        print(f"    -> 👆 Next (看过 {watch_time:.1f}s)")
        time.sleep(watch_time)


def run_capture_cycle(index):
    # 随机生成本次抓包的时长
    current_duration = random.randint(MIN_DURATION, MAX_DURATION)

    filename = f"{PACKAGE_NAME}_{VERSION_LABEL}_{index:03d}.pcap"
    remote_path = f"/sdcard/temp_capture.pcap"
    local_path = os.path.join(SAVE_DIR, filename)

    print(f"\n=== 采集进度 {index} (时长: {current_duration}s) ===")

    # 1. 启动抓包
    subprocess.Popen(
        "adb shell \"su -c 'tcpdump -i wlan0 -s 0 -w /sdcard/temp_capture.pcap'\"",
        shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )

    # 2. 交互
    start_app()
    simulate_user_behavior(current_duration)

    # 3. 停止
    adb_shell("su -c 'pkill tcpdump'")
    time.sleep(2)

    # 4. 导出
    subprocess.run(f"adb pull {remote_path} {local_path}", shell=True)
    adb_shell(f"rm {remote_path}")

    # 简单检查大小
    if os.path.exists(local_path) and os.path.getsize(local_path) > 100 * 1024:
        print(f"✅ 保存成功: {filename}")
    else:
        print(f"⚠️ 文件过小，可能失败")


if __name__ == "__main__":
    ensure_dir(SAVE_DIR)
    print(f"🚀 开始进阶采集: {VERSION_LABEL}")

    # 循环范围：从 START_INDEX 开始，跑 TOTAL_NEW_TRACES 次
    for i in range(START_INDEX, START_INDEX + TOTAL_NEW_TRACES):
        try:
            run_capture_cycle(i)
            # 随机冷却 2-5 秒
            time.sleep(random.uniform(2, 5))
        except KeyboardInterrupt:
            print("\n🛑 任务手动停止")
            adb_shell("su -c 'pkill tcpdump'")
            break