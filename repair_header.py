import os
import glob

# ================= 配置 =================
# 自动寻找最新的提取目录
# 如果找错了，请手动修改这个路径，指向包含 train/ test/ 的那个目录
base_dirs = glob.glob("datasets/extracted/*n20000*")
base_dirs.sort(reverse=True)
if not base_dirs:
    print("❌ 找不到 extracted 目录，请检查路径！")
    exit()
TARGET_DIR = base_dirs[0]

print(f"🎯 锁定目录: {TARGET_DIR}")

# 强制标签映射表
LABEL_MAP = {
    "37.4.0": "0",  # Class 0
    "33.0.0": "1",  # Class 1
    "30.0.0": "2",  # Class 2
    "27.0.0": "3",  # Class 3
    "background": "4"  # Background
}


# ========================================

def fix_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        modified = False
        new_lines = []

        for line in lines:
            # 只处理以 # 开头的注释行（文件头）
            if line.startswith("#") and "label:" in line and "csv" in line:
                # 提取文件名部分用于匹配
                # 格式示例: # .../tiktok_v37.4.0.csv label:200

                matched_label = None
                for key, val in LABEL_MAP.items():
                    if key in line:
                        matched_label = val
                        break

                if matched_label:
                    # 替换 label:xxx 为 label:正确值
                    # 使用 rsplit 确保只替换最后一个 label 标记
                    parts = line.rsplit("label:", 1)
                    if len(parts) == 2:
                        old_val = parts[1].strip()
                        if old_val != matched_label:
                            new_line = f"{parts[0]}label:{matched_label}\n"
                            new_lines.append(new_line)
                            modified = True
                            continue

            # 如果没修改，保持原样
            new_lines.append(line)

        if modified:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.writelines(new_lines)
            return True
        return False

    except Exception as e:
        print(f"⚠️ 读写错误 {filepath}: {e}")
        return False


# 主循环
count = 0
sub_folders = ['train', 'test', 'val']

print("🚀 开始修复标签错误 (Label 200 -> Label 0/1/2/3)...")

for sub in sub_folders:
    search_path = os.path.join(TARGET_DIR, sub, "*.csv")
    files = glob.glob(search_path)
    print(f"   📂 扫描 {sub}: {len(files)} 个文件")

    for f in files:
        if fix_file(f):
            count += 1
            if count % 1000 == 0:
                print(f"      已修复 {count} 个...")

print(f"\n✅ 修复完成！共修正了 {count} 个文件的头信息。")
print("现在去运行 Step 5 (Extract) 应该就不会报错了！")