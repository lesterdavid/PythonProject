import numpy as np

# 锁定你的数据文件
NPZ_FILE = "/root/autodl-tmp/extracted/app_trace_n20000_compact/stride_ws0.60_dim60_len1024_norm.npz"

try:
    data = np.load(NPZ_FILE, allow_pickle=True)
    y_train = data['y_train']  # 格式通常是 [batch, max_objects, 5] (x, y, w, h, class)

    print(f"📊 标签形状: {y_train.shape}")

    # 提取所有有效的类别标签 (假设最后一列是类别，且不为全0填充区域)
    # y_train 里的结构通常比较复杂，我们尝试扁平化统计
    # 假设每行里第4列(index 4) 是 class id

    # 这里需要根据 extract 脚本的逻辑，通常 y 是 list of arrays 或者 padded array
    # 简单起见，我们直接遍历打印前几个非空的标签

    class_counts = {}

    sample_count = 0
    for sample in y_train:
        if sample_count > 1000: break  # 只抽样检查前1000个样本
        for obj in sample:
            # 如果是 padding 的空行 (全是0)，跳过
            if np.all(obj == 0): continue

            # 获取类别 (假设是最后一列，或者第一列，根据你的 extract 逻辑)
            # 在 extracted 代码里，通常 label 是第 0 列或 最后一列
            # 我们打印一下第一个样本看看结构
            if sample_count == 0:
                print(f"🔍 样本示例 (第一行): {obj}")

            cls_id = int(obj[0])  # 假设第一列是类别 (常见做法)
            # 或者 cls_id = int(obj[-1])

            class_counts[cls_id] = class_counts.get(cls_id, 0) + 1
        sample_count += 1

    print("\n---------- 🏷️ 类别统计 (抽样前1000条) ----------")
    for cls, count in class_counts.items():
        print(f"Class {cls}: {count} 个实例")

    if len(class_counts) <= 1:
        print("\n❌ 严重警告: 确实只有一种类别！请检查 apps_labeled.txt")

except Exception as e:
    print(e)