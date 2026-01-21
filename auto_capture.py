import os
import time
import subprocess
import datetime

# ================= 配置区域 =================
# 目标 App 包名 (请先确认你的包名)
# TikTok 国际版常见: com.zhiliaoapp.musically 或 com.ss.android.ugc.trill
# 抖音国内版: com.ss.android.ugc.aweme
PACKAGE_NAME = "com.ss.android.ugc.aweme"

# 2. 版本标签 (每次换版本安装后，记得改这里！)
VERSION_LABEL = "30.0.0"

# 3. 样本数量: 论文通常每个类别用 8:2 切分
# 建议每个版本采集 100 条 (80条训练, 20条测试)
TOTAL_TRACES = 100

# 4. 采集时长:
# 目标是凑够 2048 个包。短视频 App 流量很大，通常 45-60秒 足够产生 3000+ 包。
# 宁多勿少，后期可以切，少了只能补零。
DURATION = 60

# 5. 滑动间隔: 模拟真实用户，每 5 秒刷下一个
SWIPE_INTERVAL = 5

SAVE_DIR = "./datasets/raw_pcap/"


# =============================================================

def adb_shell(cmd):
    subprocess.run(f"adb shell {cmd}", shell=True)


def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)


def start_app():
    print(f"[*] 启动 App: {PACKAGE_NAME}")
    adb_shell(f"am force-stop {PACKAGE_NAME}")
    time.sleep(1)
    # 通过 Monkey 发送 Intent 启动，兼容性最好
    adb_shell(f"monkey -p {PACKAGE_NAME} -c android.intent.category.LAUNCHER 1")
    time.sleep(8)  # 冷启动等待时间加长，确保加载完成


def simulate_user_behavior(duration):
    end_time = time.time() + duration
    print(f"[*] 模拟用户操作 ({duration}s)...")

    while time.time() < end_time:
        # 滑动坐标: (500, 1500) -> (500, 500) 耗时 300ms
        adb_shell("input swipe 500 1500 500 500 300")
        print("    -> 👆 Next Video")
        time.sleep(SWIPE_INTERVAL)


def check_file_quality(filepath):
    """检查采集的文件是否合格"""
    if not os.path.exists(filepath):
        return False
    # 获取文件大小 (字节)
    size = os.path.getsize(filepath)
    kb_size = size / 1024

    # 经验值: 60秒的视频流通常至少有 2MB (2000KB)
    # 如果小于 100KB，说明大概率抓包失败或者 App 没联网
    if kb_size < 100:
        print(f"⚠️ 警告: 文件过小 ({kb_size:.1f} KB)，可能为无效数据！")
        return False
    return True


def run_capture_cycle(index):
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    # 文件名格式严格对应: Label_Index.pcap
    filename = f"{PACKAGE_NAME}_{VERSION_LABEL}_{index:03d}.pcap"
    remote_path = f"/sdcard/temp_capture.pcap"
    local_path = os.path.join(SAVE_DIR, filename)

    print(f"\n=== 进度 {index}/{TOTAL_TRACES} [{VERSION_LABEL}] ===")

    # 1. 启动抓包
    proc = subprocess.Popen(
        "adb shell \"su -c 'tcpdump -i wlan0 -s 0 -w /sdcard/temp_capture.pcap'\"",
        shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )

    # 2. 交互
    start_app()
    simulate_user_behavior(DURATION)

    # 3. 停止
    adb_shell("su -c 'pkill tcpdump'")
    time.sleep(2)

    # 4. 导出
    subprocess.run(f"adb pull {remote_path} {local_path}", shell=True)
    adb_shell(f"rm {remote_path}")

    # 5. 质量检查
    if check_file_quality(local_path):
        print(f"✅ 采集成功: {filename}")
    else:
        print(f"❌ 采集失败，建议检查网络或手机状态。")


if __name__ == "__main__":
    ensure_dir(SAVE_DIR)
    print(f"🚀 开始论文级数据采集: {VERSION_LABEL}")
    print(f"🎯 目标: {TOTAL_TRACES} 条, 每条 {DURATION} 秒")

    for i in range(1, TOTAL_TRACES + 1):
        try:
            run_capture_cycle(i)
            print("💤 冷却 5 秒 (防止封控)...")
            time.sleep(5)
        except KeyboardInterrupt:
            print("\n🛑 任务终止")
            adb_shell("su -c 'pkill tcpdump'")
            break