import os
import glob
import pandas as pd

# 数据目录
DATA_DIR = "./datasets/app_trace/"
# 阈值：小于这个行数的文件会被视为“无效数据”删除
# 建议设为 500-1000。既然我们要凑 2048，源文件最好别太短。
MIN_PACKETS = 600

print(f"🧹 开始清洗 {DATA_DIR} 下的短文件 (阈值: {MIN_PACKETS} 行)...")

files = glob.glob(os.path.join(DATA_DIR, "*.csv"))
deleted_count = 0
total_files = len(files)

for f in files:
    try:
        # 只读行数，不读内容，速度快
        with open(f, 'rb') as fp:
            # 计算行数
            lines = sum(1 for _ in fp)

        if lines < MIN_PACKETS:
            print(f"❌ 删除短文件: {os.path.basename(f)} (仅 {lines} 行)")
            os.remove(f)
            deleted_count += 1

    except Exception as e:
        print(f"⚠️ 无法读取: {f} - {e}")

print(f"\n✅ 清洗完成！")
print(f"   - 扫描文件: {total_files}")
print(f"   - 删除文件: {deleted_count}")
print(f"   - 剩余文件: {total_files - deleted_count}")