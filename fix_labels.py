import os
import glob

# 配置
DATA_DIR = "./datasets/app_trace/"
OUT_FILE = "./datasets/apps_labeled.txt"

# 严格的标签映射
LABEL_MAP = {
    "37.4.0": 0,
    "33.0.0": 1,
    "30.0.0": 2,
    "27.0.0": 3,
    "background": 4
}

print(f"🕵️ 开始扫描 {DATA_DIR} 并修复标签...")

valid_count = 0
with open(OUT_FILE, "w") as out:
    # 扫描所有 csv
    files = glob.glob(os.path.join(DATA_DIR, "*.csv"))

    for f in files:
        basename = os.path.basename(f)
        # 去掉后缀
        name_no_ext = os.path.splitext(basename)[0]

        found_label = None
        # 匹配关键字
        for key, label in LABEL_MAP.items():
            if key in basename:
                found_label = label
                break

        if found_label is not None:
            # 写入格式:文件名(无后缀) 空格 标签
            # 例如: tiktok_v37_001 0
            out.write(f"{name_no_ext} {found_label}\n")
            valid_count += 1
        else:
            print(f"⚠️ 跳过未知文件: {basename}")

print(f"\n✅ 生成新列表: {OUT_FILE}")
print(f"📊 有效文件数: {valid_count}/{len(files)}")
