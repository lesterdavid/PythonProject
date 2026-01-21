import numpy as np
import sys

# 设置你的文件路径
NPZ_FILE = "/root/autodl-tmp/extracted/app_trace_n20000_compact/stride_ws0.60_dim60_len1024_norm.npz"

try:
    print(f"🕵️‍♂️ 正在检查数据: {NPZ_FILE}")
    data = np.load(NPZ_FILE, allow_pickle=True)

    X_train = data['X_train']
    y_train = data['y_train']

    print(f"📊 数据形状: {X_train.shape}")

    # 检查 NaN (空值)
    has_nan_x = np.isnan(X_train).any()
    has_nan_y = np.isnan(y_train).any()

    # 检查 Inf (无穷大)
    has_inf_x = np.isinf(X_train).any()

    print("\n---------- 体检报告 ----------")
    if has_nan_x:
        print("❌ 致命错误: X_train 中包含 NaN (空值)！")
        # 找出是哪一列出了问题
        nan_indices = np.where(np.isnan(X_train))
        print(f"   样本索引: {nan_indices[0][:5]}")
        print(f"   特征索引: {nan_indices[2][:5]}")
    else:
        print("✅ X_train 没有 NaN。")

    if has_inf_x:
        print("❌ 致命错误: X_train 中包含 Inf (无穷大)！")
    else:
        print("✅ X_train 没有 Inf。")

    if has_nan_y:
        print("❌ 致命错误: y_train (标签) 中包含 NaN！")
    else:
        print("✅ y_train 标签正常。")

    print("------------------------------")

    if has_nan_x or has_inf_x or has_nan_y:
        print("结论: 数据有问题，这是导致训练 Loss 为 NaN 的根本原因。")
    else:
        print("结论: 数据非常健康！问题出在训练参数（学习率太高）。")

except Exception as e:
    print(f"无法读取文件: {e}")