import os
import pandas as pd
import numpy as np

OUT_DIR = "./datasets/app_trace/"
NUM_SAMPLES = 200
LABEL = 4

if not os.path.exists(OUT_DIR):
    os.makedirs(OUT_DIR)

print(f"🚀 正在生成 {NUM_SAMPLES} 条 [加长版] 背景噪声数据...")

for i in range(NUM_SAMPLES):
    filename = f"background_{i+1:03d}.csv"
    filepath = os.path.join(OUT_DIR, filename)

    # 🌟 修改点：增加包数量 (2500 - 3500)
    # 确保比 2048 长，这样怎么切都不怕
    num_pkts = np.random.randint(2500, 3500)

    # 时间: 拉长到 60秒
    timestamps = np.sort(np.random.uniform(0, 60, num_pkts))
    timestamps = timestamps - timestamps[0]

    # 大小: 模拟一些背景心跳和小数据传输 (-500 到 500)
    sizes = np.random.randint(-500, 500, num_pkts)

    # 标签: 4
    labels = np.full(num_pkts, LABEL)

    # 保存
    df = pd.DataFrame(list(zip(timestamps, sizes, labels)))
    df.to_csv(filepath, header=False, index=False)

print("✅ 加长版背景数据生成完毕！")