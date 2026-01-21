import sys
import os
import glob
from scapy.all import rdpcap, IP
import pandas as pd

# ================= 配置区域 =================
# 1. 原始 pcap 路径
RAW_DIR = "./datasets/raw_pcap/"
# 2. 输出 csv 路径
OUT_DIR = "./datasets/app_trace/"
# 3. 手机的 IP 地址 (用于判断流量方向)
# ⚠️ 必填！请在终端运行 `adb shell ip addr show wlan0` 查看
PHONE_IP = "192.168.1.100"

# 4. 标签映射 (根据你的文件名自动打标)
# 对应 auto_capture.py 里的 VERSION_LABEL
# scripts/pcap_to_foada.py

# ... (其他配置保持不变)

# ⚠️ 务必确认你的文件名包含这些字符串
# 映射逻辑:
# Class 0: v37.4.0 (最新)
# Class 1: v33.0.0
# Class 2: v30.0.0
# Class 3: v27.0.0 (最旧)

LABEL_MAP = {
    "37.4.0": 0,
    "33.0.0": 1,
    "30.0.0": 2,
    "27.0.0": 3,
    # 如果你专门抓了 background (纯背景流量)，加上这一行，否则不用管
    # "background": 4
}

# ⚠️ 再次确认 PHONE_IP 是你刚才抓包时的 IP
# PHONE_IP = "192.168.x.x"


# ===========================================

def get_label_from_filename(filename):
    """
    文件名格式示例: com.ss.android.ugc.trill_v10_001.pcap
    我们需要提取 'v10' 并转为数字 0
    """
    base = os.path.basename(filename)
    for key, val in LABEL_MAP.items():
        if f"_{key}_" in base:  # 匹配中间的 _v10_
            return val
    return 0  # 默认标签


def process_pcap(pcap_path):
    try:
        # scapy 读取 pcap (如果文件很大可能需要一点时间)
        packets = rdpcap(pcap_path)
    except Exception as e:
        print(f"❌ 文件损坏或无法读取: {pcap_path} ({e})")
        return

    data = []
    start_time = None

    # 提取文件名
    base_name = os.path.basename(pcap_path).replace('.pcap', '')
    label = get_label_from_filename(pcap_path)

    # print(f"[*] 处理: {base_name} -> Label: {label} | 包数: {len(packets)}")

    for pkt in packets:
        # 必须是 IP 层协议
        if IP not in pkt:
            continue

        src = pkt[IP].src
        dst = pkt[IP].dst

        # 判断方向 (FOADA 核心逻辑: 出站为正，入站为负)
        if src == PHONE_IP:
            direction = 1  # 发送 (Upload)
        elif dst == PHONE_IP:
            direction = -1  # 接收 (Download)
        else:
            # 既不是发也不是收（可能是广播包），忽略
            continue

        # 时间标准化 (相对时间)
        timestamp = float(pkt.time)
        if start_time is None:
            start_time = timestamp
        rel_time = timestamp - start_time

        # 包大小 (带符号)
        # len(pkt) 包含 IP 头 + TCP/UDP 头 + 载荷
        signed_size = len(pkt) * direction

        data.append([rel_time, signed_size, label])

    # 过滤掉过短的流 (FOADA 需要 2048，太短的其实没用)
    if len(data) > 50:
        df = pd.DataFrame(data)
        # 保存为无表头的 CSV
        output_path = os.path.join(OUT_DIR, f"{base_name}.csv")
        df.to_csv(output_path, header=False, index=False)
        return True, len(data)
    else:
        return False, len(data)


if __name__ == "__main__":
    if not os.path.exists(OUT_DIR):
        os.makedirs(OUT_DIR)

    # 获取所有 pcap 文件
    pcap_files = glob.glob(os.path.join(RAW_DIR, "*.pcap"))
    print(f"🚀 开始转换格式...")
    print(f"📂 输入目录: {RAW_DIR}")
    print(f"📱 目标 IP: {PHONE_IP} (请确保此 IP 正确!)")

    success_count = 0
    for pcap in pcap_files:
        status, pkt_count = process_pcap(pcap)
        if status:
            print(f"  ✅ {os.path.basename(pcap)}: {pkt_count} pkts")
            success_count += 1
        else:
            print(f"  ⚠️ {os.path.basename(pcap)}: {pkt_count} pkts (忽略: 包太少或非本机流量)")

    print(f"\n🎉 转换完成! 成功: {success_count}/{len(pcap_files)}")
    print(f"📄 结果保存在: {OUT_DIR}")